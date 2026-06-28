"""
Extract NPC species communications from the reverse-engineered Starflight 1
data files and emit them as a self-describing XML suitable for simulating
the in-game conversation state machine.

Two data sources are used:

1. ``starflt1-out/data/instance.txt`` (canonical phrase TEXT, post-Huffman) +
   ``starflt1-out/data/instance.h`` (sib/prev/off/class/species per node, and
   absolute file offset of each node in ``starflt1-in/Starb.com``).

2. ``starflt1-in/Starb.com`` -- each instance node lives at
   ``instanceoffset`` bytes into this binary. The IHEADLEN-prefix header
   (11 bytes) plus class-specific payload (lsize per directory.h) holds the
   posture / spatial-context / frequency / action / EDL-delta bytes that
   drive ``FIND-PHRASE`` and ``EDL>POSTURE`` in
   ``starflt1-out/overlays/COMM-OV.c``.

Schema/legend tables embedded in the output XML name every code so the file
is self-sufficient for downstream simulation.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

REPO_ROOT = Path(__file__).resolve().parent
DATA_DIR = REPO_ROOT / "starflt1-out" / "data"
INSTANCE_TXT = DATA_DIR / "instance.txt"
INSTANCE_H = DATA_DIR / "instance.h"
STARB_COM = REPO_ROOT / "starflt1-in" / "Starb.com"

# instance.h has 8 lines of header (comments/typedef/decl) before the first
# node. Node N in instance.txt (1-based) corresponds to line N+8 in
# instance.h.
INSTANCE_H_HEADER_LINES = 8

# Instance node header length (IHEADLEN), constant 0x000b at 0x4ffb in
# starflt.c. Class-specific bytes begin at offset IHEADLEN.
IHEADLEN = 0x0b

# Encounter race -> name. Cross-referenced with SA-CASE in COMMSPEC-OV.c,
# the SET_STR_AS_PARAM table in STP-OV.c, and phrase content. ORIGINATOR
# .species values not in this map are emitted as UNKNOWN_<hex>.
SPECIES_NAMES: dict[int, str] = {
    0x01: "ELOWAN",
    0x02: "GAZURTOID",
    0x03: "MECHAN",          # MECHAN 9 / Group 9 / Project Noah colony AIs
    0x04: "ANCIENTS",        # binary-only signal block
    0x05: "NOMAD_PROBE",     # planet-scan telemetry transmissions
    0x06: "SPEMIN",
    0x07: "THRYNN",
    0x08: "VELOXI",
    0x09: "UHLEK",           # node present but no spoken phrases
    0x0A: "VPROBE",          # Mechan-9 sentry probes
    0x0B: "MINSTREL",
    0x10: "PLAYER_CAPTAIN",  # outbound hails / questions templates
    0x12: "RESERVED_18",
    0x13: "DISTRESS_BEACON",
    0x15: "INTERSTEL_POLICE",
}

# SUBJECT instance .species byte == subject code. Names derived from
#   - cc_THEMSELVES=0x07, cc_OTHER_RACES=0x08, cc_GEN'L-INFO=0x09,
#     cc_OLD-EMPIRE=0x0a, cc_ANCIENTS=0x0b   (COMM-OV.c)
#   - FIND-SUBJECT falls back to subject 5 ("I-DON'T-KNOW") when the
#     queried code is not found.
#   - _gt_STATEMENT pushes 0x0d, _gt_QUESTION pushes 0x0e.
#   - 0x0f is the GOODBYE/ENOUGH-TALKING / terminate subject (the first
#     declared in each FORTH originator record, hence highest sib code).
# Codes 0x03/0x04/0x0c are not used by NPC originators in the shipping data.
SUBJECT_CODE_NAMES: dict[int, str] = {
    0x00: "UNSPECIFIED",
    0x01: "HAILING",
    0x02: "HAILING_RESPONSE",
    0x03: "GOODBYE",
    0x04: "I_WONT_ANSWER",
    0x05: "I_DONT_KNOW",
    0x06: "WHATS_YOUR_ANSWER",
    0x07: "THEMSELVES",
    0x08: "OTHER_RACES",
    0x09: "GENERAL_INFO",
    0x0A: "OLD_EMPIRE",
    0x0B: "ANCIENT_ONES",
    0x0C: "RESERVED_0C",
    0x0D: "STATEMENT",        # outbound from player
    0x0E: "QUESTION",         # outbound from player
    0x0F: "ENOUGH_TALKING",   # alien-initiated terminate
}

# Posture bit values from COMM-OV.c (constant words at 0xdadf .. 0xdaef).
POSTURE_BITS: list[tuple[int, str]] = [
    (0x01, "OBSEQUIOUS"),
    (0x02, "FRIENDLY"),
    (0x04, "NEUTRAL"),
    (0x08, "HOSTILE"),
    (0x10, "FIGHT"),
]

# SPACIAL-CONTEXT values used by FIND-PHRASE (LSC AND SPACIAL-CONTEXT).
# SPACIAL-CONTEXT is set to 1 in deep space, 2 over a homeworld, so an LSC
# byte of 1 means SPACE-only, 2 means HOMEWORLD-only, 3 means BOTH.
LSC_BITS: list[tuple[int, str]] = [
    (0x01, "SPACE"),
    (0x02, "HOMEWORLD"),
]

# Unconditional-Action sentinels. ACTION-CASE in COMM-OV.c selects:
#   case 0 (+!EDL)        -> apply UA as a signed delta to EDL
#   case 1 (A>TERMINATE)  -> force termination of comm
#   default (DROP)        -> no-op
# DO-UA maps the raw byte: ==+127 -> case 1, ==-127 -> default, else case 0.
# So +127 = TERMINATE sentinel, -127 = NO-OP sentinel, anything else is an
# EDL delta (the byte value itself).
UA_TERMINATE = 0x7F
UA_NOOP = 0x81  # signed -0x7f


def name_posture(mask: int) -> str:
    names = [n for bit, n in POSTURE_BITS if mask & bit]
    extra = mask & ~sum(bit for bit, _ in POSTURE_BITS) & 0xFF
    if extra:
        names.append(f"raw_extra=0x{extra:02x}")
    return " ".join(names) if names else "(none)"


def name_lsc(mask: int) -> str:
    names = [n for bit, n in LSC_BITS if mask & bit]
    extra = mask & ~sum(bit for bit, _ in LSC_BITS) & 0xFF
    if extra:
        names.append(f"raw_extra=0x{extra:02x}")
    return " ".join(names) if names else "(none)"


def name_ua(byte: int) -> tuple[str, int]:
    """Decode a raw UA byte. Returns (label, signed_delta).

    signed_delta is only meaningful when label == "DELTA_EDL".
    """
    signed = byte - 256 if byte & 0x80 else byte
    if byte == UA_TERMINATE:
        return ("TERMINATE", 0)
    if byte == UA_NOOP:
        return ("NO_OP", 0)
    return ("DELTA_EDL", signed)


def signed_byte(b: int) -> int:
    return b - 256 if b & 0x80 else b


# ---------------------------------------------------------------------------
# instance.h / instance.txt parsing
# ---------------------------------------------------------------------------
INSTANCE_H_RE = re.compile(
    r"\.instanceoffset=0x(?P<off>[0-9a-fA-F]+),"
    r"\s*\.sib=0x(?P<sib>[0-9a-fA-F]+),"
    r"\s*\.prev=0x(?P<prev>[0-9a-fA-F]+),"
    r"\s*\.off=0x(?P<child>[0-9a-fA-F]+),"
    r"\s*\.class=0x(?P<cls>[0-9a-fA-F]+),"
    r"\s*\.species=0x(?P<spec>[0-9a-fA-F]+)"
)

NODE_RE = re.compile(r"^(?P<indent> *)(?P<name>[A-Z][A-Z0-9\-/_]*)\b(?P<rest>.*)$")


def read_instance_h(path: Path) -> list[dict[str, int] | None]:
    """Index 1-based to match instance.txt line numbers. Each entry is a
    dict with off/sib/prev/child/cls/spec, or None."""
    raw = path.read_text(encoding="ascii", errors="replace").splitlines()
    table: list[dict[str, int] | None] = [None]
    for txt_line_no in range(1, len(raw) - INSTANCE_H_HEADER_LINES + 1):
        line = raw[txt_line_no + INSTANCE_H_HEADER_LINES - 1]
        m = INSTANCE_H_RE.search(line)
        if m:
            table.append({k: int(v, 16) for k, v in m.groupdict().items()})
        else:
            table.append(None)
    return table


def parse_instance_tree(txt_path: Path) -> list[tuple[int, int, str, str]]:
    """Return flat list of (line_no, indent, name, rest)."""
    nodes: list[tuple[int, int, str, str]] = []
    for line_no, line in enumerate(
        txt_path.read_text(encoding="ascii", errors="replace").splitlines(),
        start=1,
    ):
        if not line.strip():
            continue
        m = NODE_RE.match(line)
        if not m:
            continue
        nodes.append(
            (line_no, len(m.group("indent")), m.group("name"),
             m.group("rest").strip())
        )
    return nodes


# ---------------------------------------------------------------------------
# Binary decoders (Starb.com)
# ---------------------------------------------------------------------------

def read_node_bytes(blob: bytes, instanceoffset: int, length: int) -> bytes:
    return blob[instanceoffset:instanceoffset + length]


def decode_originator(blob: bytes, off: int) -> dict[str, object]:
    """ORIGINATOR class-specific bytes (offsets relative to start of node).

    Layout per COMM-OV.c / COMM_CMP.md PCOMP-Ifields:
      0x0b TC    text color
      0x0c TX    talkativeness%
      0x0d SURR  surrender flag (decompile calls it CSF)
      0x0e UNKNWS unknown ship power
      0x0f TP    transport ship power
      0x10 SS    scout ship power
      0x11 WS    warship power
      0x12 I-EDL initial EDL (decompile calls it BASE-EDL)
      0x13 AET   A EDL threshold
      0x14 BET   B EDL threshold
      0x15 CET   C EDL threshold
      0x16 OPE   obsequious-player-posture-effect
      0x17 FPE   friendly-player-posture-effect
      0x18 HPE   hostile-player-posture-effect
      0x19 MSW   max syllables / word
      0x1a..0x1c VST-PTR (3 bytes: pointer to syllable table)
      0x1d BLT-FIL (decompile calls it CPIC; comm-screen picture pointer)
    """
    b = read_node_bytes(blob, off, IHEADLEN + 0x13)
    return {
        "text_color": b[0x0b],
        "talkativeness": b[0x0c],
        "surrender": bool(b[0x0d]),
        "unknown_ship_power": b[0x0e],
        "transport_power": b[0x0f],
        "scout_power": b[0x10],
        "warship_power": b[0x11],
        "initial_edl": b[0x12],
        "a_edl_threshold": b[0x13],
        "b_edl_threshold": b[0x14],
        "c_edl_threshold": b[0x15],
        # Posture effects are signed -- player being friendly toward an
        # Elowan nudges them more friendly (+), toward a Gazurtoid does the
        # opposite (-).
        "obsequious_posture_effect": signed_byte(b[0x16]),
        "friendly_posture_effect": signed_byte(b[0x17]),
        "hostile_posture_effect": signed_byte(b[0x18]),
        "max_syllables_per_word": b[0x19],
        "vst_ptr": int.from_bytes(b[0x1a:0x1d], "little"),
    }


def decode_phrasecontrl(blob: bytes, off: int) -> dict[str, object]:
    """PHRASECONTRL class-specific bytes:
      0x0b LSC    legal spatial context mask
      0x0c LP     legal posture mask
      0x0d FC     frequency count (LEAST-USED rotation)
      0x0e UA     unconditional action (signed; +127 TERM, -127 NO-OP, else delta)
      0x0f DEDLN  delta EDL on "No" answer
      0x10 DEDLY  delta EDL on "Yes" answer
    """
    b = read_node_bytes(blob, off, IHEADLEN + 0x06)
    return {
        "lsc": b[0x0b],
        "lp": b[0x0c],
        "fc": b[0x0d],
        "ua": b[0x0e],
        "dedln": signed_byte(b[0x0f]),
        "dedly": signed_byte(b[0x10]),
    }


# ---------------------------------------------------------------------------
# Tree walk / XML build
# ---------------------------------------------------------------------------

def species_label(sp: int | None) -> str:
    if sp is None:
        return "UNKNOWN"
    return SPECIES_NAMES.get(sp, f"UNKNOWN_0x{sp:02x}")


def subject_label(code: int) -> str:
    return SUBJECT_CODE_NAMES.get(code, f"UNKNOWN_0x{code:02x}")


def extract_string(rest: str) -> str | None:
    m = re.match(r"^'(?P<text>.*)'$", rest)
    return m.group("text") if m else None


def append_legend(root: ET.Element) -> None:
    legend = ET.SubElement(root, "legend")
    legend.set("purpose",
               "Symbol tables for postures, spatial contexts, subject codes "
               "and unconditional-action sentinels, derived from "
               "starflt1-out/overlays/COMM-OV.c.")

    sub = ET.SubElement(legend, "postures")
    sub.set("source", "COMM-OV.c constants at 0xdadf..0xdaef")
    for bit, name in POSTURE_BITS:
        ET.SubElement(sub, "posture", attrib={
            "bit": f"0x{bit:02x}",
            "name": name,
        })

    sub = ET.SubElement(legend, "spatial_contexts")
    sub.set("source", "COMM-OV.c -- SPACIAL-CONTEXT @ values")
    for bit, name in LSC_BITS:
        ET.SubElement(sub, "context", attrib={
            "bit": f"0x{bit:02x}",
            "name": name,
        })

    sub = ET.SubElement(legend, "subject_codes")
    sub.set("source",
            "COMM-OV.c THEMSELVES..ANCIENTS constants + FORTH source "
            "(webarchive/md/COMM_CMP.md PCOMP-Constants table)")
    for code, name in sorted(SUBJECT_CODE_NAMES.items()):
        ET.SubElement(sub, "subject_code", attrib={
            "code": f"0x{code:02x}",
            "name": name,
        })

    sub = ET.SubElement(legend, "unconditional_actions")
    sub.set("source", "COMM-OV.c ACTION-CASE / DO-UA")
    ET.SubElement(sub, "action", attrib={
        "raw_byte": f"0x{UA_TERMINATE:02x}",
        "name": "TERMINATE",
        "note": "force end of conversation",
    })
    ET.SubElement(sub, "action", attrib={
        "raw_byte": f"0x{UA_NOOP:02x}",
        "name": "NO_OP",
        "note": "ignored (signed -127 sentinel)",
    })
    ET.SubElement(sub, "action", attrib={
        "raw_byte": "(other)",
        "name": "DELTA_EDL",
        "note": "signed byte added to encounter EDL",
    })

    sub = ET.SubElement(legend, "originator_fields")
    sub.set("source",
            "COMM-OV.c IFieldType decls 0xd96b..0xd9a7 + webarchive/md/"
            "COMM_CMP.md PCOMP-Ifields. Offsets are relative to node start "
            "(IHEADLEN=0x0b).")
    for off, name, desc in [
        (0x0b, "TC", "text color"),
        (0x0c, "TX", "talkativeness % (0..100)"),
        (0x0d, "SURR", "surrender flag (decompile: CSF)"),
        (0x0e, "UNKNWS", "unknown ship power"),
        (0x0f, "TP", "transport ship power"),
        (0x10, "SS", "scout ship power"),
        (0x11, "WS", "warship power"),
        (0x12, "I_EDL", "initial encounter-disposition-level"),
        (0x13, "AET", "A EDL threshold (FRIENDLY/NEUTRAL boundary)"),
        (0x14, "BET", "B EDL threshold (NEUTRAL/HOSTILE boundary)"),
        (0x15, "CET", "C EDL threshold (HOSTILE/FIGHT boundary)"),
        (0x16, "OPE", "obsequious player posture effect (signed)"),
        (0x17, "FPE", "friendly player posture effect (signed)"),
        (0x18, "HPE", "hostile player posture effect (signed)"),
        (0x19, "MSW", "max syllables per word"),
        (0x1a, "VST_PTR", "syllable-table pointer (3 bytes)"),
    ]:
        ET.SubElement(sub, "field", attrib={
            "offset": f"0x{off:02x}",
            "name": name,
            "description": desc,
        })

    sub = ET.SubElement(legend, "phrasecontrl_fields")
    sub.set("source", "COMM-OV.c LSC/LP/FC/UA/DEDLN/DEDLY at 0xd94d..0xd966")
    for off, name, desc in [
        (0x0b, "LSC", "legal spatial-context mask (matches SPACIAL-CONTEXT)"),
        (0x0c, "LP", "legal-posture bitmask"),
        (0x0d, "FC", "frequency count (used for LEAST-USED rotation)"),
        (0x0e, "UA", "unconditional action / EDL delta"),
        (0x0f, "DEDLN", "delta EDL on 'No' answer (signed)"),
        (0x10, "DEDLY", "delta EDL on 'Yes' answer (signed)"),
    ]:
        ET.SubElement(sub, "field", attrib={
            "offset": f"0x{off:02x}",
            "name": name,
            "description": desc,
        })

    notes = ET.SubElement(legend, "simulation_notes")
    notes.text = (
        "Per-encounter state: SPACIAL_CONTEXT (1=space, 2=homeworld), EDL "
        "(integer, posture is derived from EDL vs originator's AET/BET/CET "
        "thresholds: FRIENDLY < AET <= NEUTRAL < BET <= HOSTILE < CET <= "
        "FIGHT, with OBSEQUIOUS reached when EDL/strength exceeds a "
        "separate dynamic threshold -- see EDL>POSTURE in COMM-OV.c). "
        "Phrase selection (FIND-PHRASE): for the current SUBJECT the engine "
        "picks the PHRASECONTRL whose LP mask & POSTURE_BIT and LSC mask & "
        "SPACIAL_CONTEXT are both non-zero, preferring the one with the "
        "lowest FC; FC is then bumped. Player input flows back through "
        "DEDLY (on 'YES') or DEDLN (on 'NO') and UA, which may add an "
        "EDL delta or force TERMINATE."
    )


def build_xml(
    nodes: list[tuple[int, int, str, str]],
    h_table: list[dict[str, int] | None],
    starb_blob: bytes,
) -> ET.Element:
    root = ET.Element("comms", attrib={
        "source": "Starflight 1 (starflt1-in)",
        "extracted_from": "instance.txt + instance.h + Starb.com bytes",
    })
    append_legend(root)

    cur_species: ET.Element | None = None
    cur_species_indent = -1
    cur_subject: ET.Element | None = None
    cur_subject_indent = -1
    cur_phrase: ET.Element | None = None
    cur_phrase_indent = -1
    cur_box: ET.Element | None = None
    cur_box_indent = -1
    subject_index = 0
    phrase_index = 0

    for line_no, indent, name, rest in nodes:
        if cur_phrase is not None and indent <= cur_phrase_indent:
            cur_phrase = None
        if cur_subject is not None and indent <= cur_subject_indent:
            cur_subject = None
        if cur_box is not None and indent <= cur_box_indent:
            cur_box = None
        if (cur_species is not None
                and indent <= cur_species_indent
                and name != "STRING"):
            cur_species = None

        h = h_table[line_no] if line_no < len(h_table) else None

        if name == "ORIGINATOR":
            sp = h["spec"] if h else None
            species_attrib = {
                "id": str(sum(1 for c in root if c.tag == "species") + 1),
                "line": str(line_no),
                "species_id": f"0x{sp:02x}" if sp is not None else "?",
                "species_name": species_label(sp),
            }
            cur_species = ET.SubElement(root, "species", attrib=species_attrib)
            cur_species_indent = indent
            cur_subject = None
            cur_phrase = None
            subject_index = 0
            if h is not None:
                fields = decode_originator(starb_blob, h["off"])
                cur_species.set("instance_offset", f"0x{h['off']:06x}")
                orig_el = ET.SubElement(cur_species, "originator_record")
                for k, v in fields.items():
                    e = ET.SubElement(orig_el, k.replace("_", "-"))
                    e.text = str(v)
            continue

        if cur_species is None:
            continue

        if name == "BOX":
            # The BOX child of an ORIGINATOR holds the 32-entry syllable
            # table (VST) used by MOVE-SYLLABLES / A-WORD for the alien-
            # language scramble. Collect its STRING children.
            cur_box = ET.SubElement(cur_species, "syllables", attrib={
                "line": str(line_no),
            })
            cur_box_indent = indent
            cur_subject = None
            cur_phrase = None
            continue

        if name == "STRING" and cur_box is not None:
            text = extract_string(rest)
            syl = ET.SubElement(cur_box, "syl")
            syl.text = text if text is not None else ""
            continue

        if name == "SUBJECT":
            subject_index += 1
            phrase_index = 0
            code = h["spec"] if h else None
            attrib = {
                "index": str(subject_index),
                "line": str(line_no),
            }
            if code is not None:
                attrib["code"] = f"0x{code:02x}"
                attrib["name"] = subject_label(code)
                attrib["instance_offset"] = f"0x{h['off']:06x}"
            cur_subject = ET.SubElement(cur_species, "subject", attrib=attrib)
            cur_subject_indent = indent
            cur_phrase = None
            continue

        if cur_subject is None:
            continue

        if name == "PHRASECONTRL":
            phrase_index += 1
            attrib = {
                "index": str(phrase_index),
                "line": str(line_no),
            }
            if h is not None:
                attrib["instance_offset"] = f"0x{h['off']:06x}"
            cur_phrase = ET.SubElement(cur_subject, "phrase", attrib=attrib)
            cur_phrase_indent = indent
            if h is not None:
                pc = decode_phrasecontrl(starb_blob, h["off"])
                ua_label, ua_delta = name_ua(pc["ua"])

                lp_el = ET.SubElement(cur_phrase, "legal-postures")
                lp_el.set("mask", f"0x{pc['lp']:02x}")
                lp_el.text = name_posture(pc["lp"])

                lsc_el = ET.SubElement(cur_phrase, "legal-spatial-contexts")
                lsc_el.set("mask", f"0x{pc['lsc']:02x}")
                lsc_el.text = name_lsc(pc["lsc"])

                fc_el = ET.SubElement(cur_phrase, "freq-count")
                fc_el.text = str(pc["fc"])

                ua_el = ET.SubElement(cur_phrase, "unconditional-action")
                ua_el.set("raw_byte", f"0x{pc['ua']:02x}")
                ua_el.set("kind", ua_label)
                if ua_label == "DELTA_EDL":
                    ua_el.set("delta_edl", str(ua_delta))
                ua_el.text = ua_label

                dn_el = ET.SubElement(cur_phrase, "delta-edl-on-no")
                dn_el.text = str(pc["dedln"])
                dy_el = ET.SubElement(cur_phrase, "delta-edl-on-yes")
                dy_el.text = str(pc["dedly"])
            continue

        if name == "STRING" and cur_phrase is not None:
            text = extract_string(rest)
            if text is not None:
                text_el = ET.SubElement(cur_phrase, "text")
                text_el.text = text
            cur_phrase = None  # phrase fully populated
            continue

    return root


def prettify(elem: ET.Element) -> str:
    rough = ET.tostring(elem, encoding="utf-8")
    parsed = minidom.parseString(rough)
    return parsed.toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path,
                        default=REPO_ROOT / "starflt1_npc_comms.xml")
    parser.add_argument("--instance-txt", type=Path, default=INSTANCE_TXT)
    parser.add_argument("--instance-h", type=Path, default=INSTANCE_H)
    parser.add_argument("--starb", type=Path, default=STARB_COM)
    args = parser.parse_args()

    for required in (args.instance_txt, args.instance_h, args.starb):
        if not required.is_file():
            print(f"missing {required}", file=sys.stderr)
            return 1

    h_table = read_instance_h(args.instance_h)
    nodes = parse_instance_tree(args.instance_txt)
    starb_blob = args.starb.read_bytes()
    root = build_xml(nodes, h_table, starb_blob)

    args.out.write_text(prettify(root), encoding="utf-8")

    species_elems = [c for c in root if c.tag == "species"]
    n_species = len(species_elems)
    n_subjects = sum(len(sp) - 1 for sp in species_elems)  # -1 for orig record
    n_phrases = sum(
        sum(1 for sub in sp if sub.tag == "subject" for _ in sub.findall("phrase"))
        for sp in species_elems
    )
    print(f"wrote {args.out} -- {n_species} species, "
          f"{n_subjects} subjects, {n_phrases} phrases")
    for sp in species_elems:
        sid = sp.get("species_id")
        nm = sp.get("species_name")
        subs = [c for c in sp if c.tag == "subject"]
        phr_total = sum(len(s) for s in subs)
        print(f"  {sid:>5}  {nm:<18}  subjects={len(subs):<3}  phrases={phr_total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
