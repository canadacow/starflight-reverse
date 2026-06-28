"""
Build a browser-based, instruction-faithful emulation of the Starflight 1
COMM module (COMM-OV + COMMSPEC-OV overlays).

Every predicate, action, and expert-system rule in the embedded JS is a
1:1 transcription of the decompiled FORTH words in
``starflt1-out/overlays/COMM-OV.c`` (binary semantics, NOT the Nov-85
work-in-progress source listing -- several words were renamed between the
two; e.g. the shipped binary's ?WANT-TO-TALK is the OK-TALK deadline check
while ?OK-TO-TALK rolls the dice).

Each JS function carries the address/line of the FORTH word it transcribes.

Data comes from starflt1_npc_comms.xml (phrase trees with LP/LSC/FC/UA/
DEDLN/DEDLY bytes, originator records, and syllable tables).
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_XML = REPO_ROOT / "starflt1_npc_comms.xml"
DEFAULT_OUT = Path(__file__).resolve().parent / "comms_simulator.html"


def parse_int(text: str | None) -> int:
    if text is None:
        return 0
    text = text.strip()
    if text.startswith("0x") or text.startswith("-0x"):
        return int(text, 16)
    if text.lower() in ("true", "false"):
        return 1 if text.lower() == "true" else 0
    return int(text)


def xml_to_data(xml_path: Path) -> dict:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    species_list = []
    for sp in root.findall("species"):
        orig = sp.find("originator_record")
        rec = {}
        if orig is not None:
            for c in orig:
                tag = c.tag.replace("-", "_")
                rec[tag] = parse_int(c.text)
        subjects = []
        for sub in sp.findall("subject"):
            phrases = []
            for phr in sub.findall("phrase"):
                lp = phr.find("legal-postures")
                lsc = phr.find("legal-spatial-contexts")
                fc = phr.find("freq-count")
                ua = phr.find("unconditional-action")
                dedln = phr.find("delta-edl-on-no")
                dedly = phr.find("delta-edl-on-yes")
                txt = phr.find("text")
                phrases.append({
                    "lp": parse_int(lp.get("mask")) if lp is not None else 0,
                    "lsc": parse_int(lsc.get("mask")) if lsc is not None else 0,
                    "fc": parse_int(fc.text) if fc is not None else 0,
                    "ua": parse_int(ua.get("raw_byte")) if ua is not None else 0x81,
                    "dedln": parse_int(dedln.text) if dedln is not None else 0,
                    "dedly": parse_int(dedly.text) if dedly is not None else 0,
                    "text": (txt.text or "") if txt is not None else "",
                })
            subjects.append({
                "code": parse_int(sub.get("code", "0")),
                "phrases": phrases,
            })
        syl_el = sp.find("syllables")
        syllables = [s.text or "" for s in syl_el.findall("syl")] if syl_el is not None else []
        species_list.append({
            "species_id": parse_int(sp.get("species_id", "0")),
            "species_name": sp.get("species_name", "?"),
            "originator": rec,
            "subjects": subjects,
            "syllables": syllables,
        })
    return {"species": species_list}


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Starflight 1 -- COMM-OV emulation</title>
<style>
  :root {
    --bg:#0b1020; --panel:#121933; --fg:#e6e9f4; --muted:#95a0c8;
    --accent:#5cc8ff; --line:#2a325a;
  }
  html,body{background:var(--bg);color:var(--fg);margin:0;
    font:14px/1.45 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
  body{padding:14px;max-width:1020px;margin:0 auto;}
  h1{font-size:17px;margin:0 0 8px;color:var(--accent);letter-spacing:.04em;}
  .row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;}
  .panel{background:var(--panel);border:1px solid var(--line);border-radius:6px;
    padding:10px 12px;margin-bottom:10px;}
  label{color:var(--muted);}
  select,button,input[type=number]{background:#1b234a;color:var(--fg);
    border:1px solid var(--line);border-radius:4px;padding:6px 10px;font:inherit;cursor:pointer;}
  button:hover{background:#243168;}
  button:disabled{opacity:.35;cursor:default;}
  #ct{background:#000;border:2px solid var(--line);border-radius:4px;
    padding:10px 12px;height:330px;overflow-y:auto;white-space:pre-wrap;
    font-size:15px;line-height:1.35;width:100%;box-sizing:border-box;}
  #ct .sys{color:#888;}
  .statgrid{display:grid;grid-template-columns:repeat(6,auto);gap:3px 16px;font-size:12px;color:var(--muted);}
  .statgrid b{color:var(--fg);}
  h3{font-size:11px;margin:8px 0 4px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;}
  #pagewait{display:none;color:#ff0;}
</style>
</head>
<body>
  <h1>STARFLIGHT 1 -- COMM MODULE (COMM-OV binary transcription)</h1>

  <div class="panel">
    <div class="row">
      <label>Species:</label><select id="species"></select>
      <label>Encounter:</label>
      <select id="ctx"></select>
      <button id="reset">New Encounter</button>
      <label>Seed:</label><input type="number" id="rngSeed" value="1" min="0" max="65535" style="width:70px">
      <label>COMM skill:</label><input type="number" id="commSkill" value="125" min="0" max="250" style="width:64px"
        title="COMM-OFF-SKILL: ?SCRAMBLE garbles alien words when hash%250 > skill. 250 = never garble.">
    </div>
  </div>

  <div class="panel">
    <h3>Ship state</h3>
    <div class="row" style="font-size:12px">
      <label><input type="checkbox" id="shieldsUp"> Shields up</label>
      <label><input type="checkbox" id="weaponsArmed"> Weapons armed</label>
      <label>Crew:</label>
      <label><input type="checkbox" id="crewHuman" checked> Human</label>
      <label><input type="checkbox" id="crewThrynn"> Thrynn</label>
      <label><input type="checkbox" id="crewElowan"> Elowan</label>
      <label title="WDA65 - A-STRENGTH drives the OBSEQUIOUS branch of EDL>POSTURE">P-str-adv:</label>
      <input type="number" id="strAdv" value="0" min="-50" max="50" style="width:60px">
    </div>
    <div class="row" style="font-size:12px">
      <label>Hold:</label>
      <label><input type="checkbox" id="hasStone"> Focusing Stone</label>
      <label><input type="checkbox" id="hasEgg"> Small Egg</label>
      <label><input type="checkbox" id="hasPlutonium"> Plutonium</label>
      <label><input type="checkbox" id="elanIntact" checked> Elan intact</label>
      <label>Energy:</label><input type="number" id="energy" value="100" min="0" max="999" style="width:64px">
    </div>
  </div>

  <div class="panel">
    <div class="statgrid" id="stats"></div>
  </div>

  <div class="panel">
    <div id="ct"></div>
    <div id="pagewait">*** PRESS [+] OR CLICK TO CONTINUE ***</div>
  </div>

  <div class="panel">
    <div class="row" id="buttons"></div>
  </div>

<script>
const DATA = __DATA__;

/* SPACIAL-CONTEXT = encounter instance ?HOME-PLANET byte + 1, per
   ENCSETUP @HYPER-OV.c:1311 ("61 11 1 IFIELD: ?HOME-PLANET (spacial
   context field)" per the HYPER-OV listing). The flag is data, set per
   encounter definition in ENCTRS: the `HOMeworld> TRUE` block covers
   exactly four encounters (VELOX 150,148 / THRYNN 129,33 / GAZURTOID
   86,55 / SPEMIN 82,148), and the shipped VELOX-PROBE drones also carry
   flag=1. Everything else -- including every MECHAN encounter (Heaven
   included) -- runs context 1.

   The selector below lists each race's REAL encounter sites with the
   context the engine would receive. */
const ENC_SITES = {
  0x01:[[1,'Elowan ship encounter']],
  0x02:[[1,'Gazurtoid ship encounter'],[2,'Gazurtoid homeworld orbit (86,55)']],
  0x03:[[1,'Mechan encounter (Heaven system)']],
  0x04:[[1,'Ancient signal']],
  0x05:[[1,'Nomad probe']],
  0x06:[[1,'Spemin ship encounter'],[2,'Spemin homeworld orbit (82,148)']],
  0x07:[[1,'Thrynn ship encounter'],[2,'Thrynn homeworld orbit (129,33)']],
  0x08:[[1,'Veloxi ship encounter'],[2,'Votiputox orbit (150,148)']],
  0x09:[[1,'Uhlek ship encounter']],
  0x0a:[[2,'Veloxi guard drone (Sphexi)']],
  0x0b:[[1,'Minstrel encounter']],
  0x12:[[1,'Encounter']],
  0x13:[[1,'Derelict / distress beacon']],
  0x15:[[1,'Interstel police']],
};

/* ====================================================================
   FRND / RRND -- starflt.c:12942/12956. 16-bit LCG, exact.
   ==================================================================== */
let SEED = 1;
function FRND(){ SEED = ((SEED * 0x7ABD + 0x1B0F) & 0xFFFF) >>> 0; return SEED; }
function RRND(lo, hi){ return lo + (((FRND() * ((hi - lo) & 0xFFFF)) >>> 16) & 0xFFFF); }
function BIT(n){ return (1 << n) & 0xFFFF; }

function TIME(){ return Date.now(); }   // engine TIME 2@ is a ms counter

/* ====================================================================
   FORTH variables (exact names; one object per encounter)
   ==================================================================== */
let V = null;
let AORIG = null;        // alien species data object  ((AORIGINATOR))
let PCAPT = null;        // PLAYER_CAPTAIN species data ((COMM-OFF originator))
let CURORIG = null;      // (ORIGINATOR) -- AORIG or PCAPT
let LOOP = 0;            // 1 = CL1 (pre-comm), 2 = COMM-LOOP2 (in-comm)
let BTN = 'none';        // .BTN-TEXT state: hail|posture|menu|yn|subjects|none
let postureCont = null;  // >BUTTON continuation for >P-POSTURE modal
let CTCOLOR = '#fff';
let SA_PENDING = false;  // 'XCOMM MODULE queued at COMM-LOOP2 entry
let saYN = null;         // XY/N continuation for COMMSPEC special actions
let vprobe = null;

function freshVars(){
  return {
    EDL:0, 'A-POSTU':4, '%TALK':0,
    'OK-TALK':0, 'TIRED-TIME':0, 'LAST-LEN':0,
    '#A-PHRASES':0, '#A-PHRASES-LIMIT':0, '#A-HAILS':0, '#P-PHRASES':0,
    'P-QUES':0, 'P-SUBJECT':0, 'A-SUBJECT':14, SUBJECT:0, POSTURE:0,
    HAILER:0, TERMINA:0, '(LOCK-OUT)':0,
    '?WAITING-FOR-ANSWER':0, '?A-TALKING':0,
    'P-POSTURE':0, 'P-POSTURES':0,
    'A-STRENGTH':0, WDA65:0,                  // strength diff drives OBSEQUIOUS
    'P-STRENGTH':0,                            // binary reuses this as ?NEW-QUESTION
    '?P-RESPOND':0, '?HAS-SURRENDERED':0, '?CALLED':0, '?SCANNED':0,
    '?FIRED-WEAPONS':0, 'ALIEN-RACE':0, 'COMM-OFF-SKILL':125,
    '(PHRASE)':null, 'A-QUES':null,
    '#VESS':1, AVCNT:1,
    '?A-SHIELDS-UP':0, '?A-WEAP':0,
    'SPACIAL-CONTEXT':1, 'CONTEXT-ID#':4,
    '?COMM-BTNS':0, '(STOP-COMM)':0,
    WDA61:0,                                   // foreign-language flag
    'P-RACES':0,
    CTX:0, CTCNT:0,
    shieldFlagBit:0, weaponFlagBit:0,          // WD9CA bits 0x10/0x20 (change flags)
    shieldsUp:0, weaponsArmed:0,
    'A-SYLLABLES':[], 'A-CAPT':'', 'A-SHIP':'',
    'P-CAPT':'GORDON', 'P-SHIP':'PLEIADES',
  };
}

/* ====================================================================
   CT text window -- (PHRASE>CT) @COMM-OV.c:2407, WORD>CT @2125,
   CTSCROLL @2087, WE1F0 page pause @2024.
   Engine draws via INT10h (fast); render queue is cosmetic-async while
   engine state mutates synchronously (matching .TTY's blocking nature:
   the main tick is gated on RENDERING).
   ==================================================================== */
const ctEl = () => document.getElementById('ct');
let renderQ = [];
let RENDERING = false;
const WORD_MS = 24;        // visual word cadence (engine: INT10h-fast)
const PAGE_WAIT_MS = 12000;// WE1F0: 0x2EE0 ms or keypress '+'

function qOp(op){ renderQ.push(op); if (!RENDERING) drainQ(); }
function drainQ(){
  if (renderQ.length === 0){ RENDERING = false; refreshUI(); return; }
  RENDERING = true;
  const op = renderQ.shift();
  if (op.t === 'line'){            // CTINIT/.TTY -- header line, instant
    const d = document.createElement('div');
    if (op.cls) d.className = op.cls;
    d.style.color = op.color || '#fff';
    d.textContent = op.text;
    ctEl().appendChild(d); ctEl().scrollTop = ctEl().scrollHeight;
    setTimeout(drainQ, 0);
  } else if (op.t === 'words'){    // (PHRASE>CT) word loop
    const d = document.createElement('div');
    d.style.color = op.color || '#fff';
    ctEl().appendChild(d);
    let i = 0, col = 0, lines = 1, shown = '';
    function step(){
      if (i >= op.words.length){ ctEl().scrollTop = ctEl().scrollHeight; setTimeout(drainQ, 0); return; }
      const w = op.words[i++];
      // ?WORD-FIT @2074: CTX + len < 0x26 (38 cols) else CTSCROLL
      if (col + w.length >= 0x26){
        shown += '\n'; col = 0; lines += 1;
        // CTSCROLL @2087: CTCNT>7 -> WE1F0 12 s page pause
        if (lines > 7){
          lines = 0;
          d.textContent = shown; ctEl().scrollTop = ctEl().scrollHeight;
          pageWait(() => { step(); });
          return;
        }
      }
      if (col !== 0 && w[0] !== '.'){ shown += ' '; col += 1; }
      shown += w; col += w.length;
      d.textContent = shown;
      ctEl().scrollTop = ctEl().scrollHeight;
      setTimeout(step, WORD_MS);
    }
    step();
  } else if (op.t === 'delay'){
    setTimeout(drainQ, op.ms);
  }
}
function pageWait(cont){
  const pw = document.getElementById('pagewait');
  pw.style.display = 'block';
  let done = false;
  function go(){ if (done) return; done = true;
    pw.style.display = 'none';
    document.removeEventListener('keydown', onk);
    pw.removeEventListener('click', go);
    cont();
  }
  function onk(e){ if (e.key === '+'){ go(); } }
  document.addEventListener('keydown', onk);
  pw.addEventListener('click', go);
  setTimeout(go, PAGE_WAIT_MS);
}
function sysLine(text){ qOp({t:'line', text:text, color:'#888', cls:'sys'}); }

/* ====================================================================
   Phrase template pipeline:
   PARSE/SPECIAL @2387, SPECIAL-CASE @2348, (?SUBJECT) @2310,
   OPTION$ @2231, ?SCRAMBLE @1829, A-WORD @1763, HASH-WORD @1683,
   A-SYLL @1752.
   ==================================================================== */
// (?SUBJECT) @2310 -- '/' splice by P-QUES
function subjSplice(){
  switch (V['P-QUES']){
    case 7:  return ['YOUR','RACE'];          // YOU$
    case 8:  return ['OTHER','RACES'];        // OTHER$
    case 10: return ['THE','OLD','EMPIRE'];   // OEMP
    case 11: return ['THE','ANCIENTS'];       // ANC$
    default: return [];                       // NO$
  }
}
// HASH-WORD @1683: sum of bytes
function hashWord(w){ let s = 0; for (let i = 0; i < w.length; i++) s = (s + w.charCodeAt(i)) & 0xFFFF; return s; }
// A-WORD @1763
function aWord(w){
  const msw = AORIG.originator.max_syllables_per_word || 1;
  const n = w.length % msw;
  let out = '';
  const h = hashWord(w);
  for (let i = 1; i < n + 2; i++){
    const idx = (h * i) % 0x20;
    out += (V['A-SYLLABLES'][idx] || '');
  }
  return out || w;
}
// ?SCRAMBLE @1829: WDA61 AND ?A-TALKING AND CONTEXT-ID#==4,
// AND (addr*len)%250 > COMM-OFF-SKILL. addr = position of word in the
// LSCAN buffer; we use a stable per-word pseudo-address.
function qSCRAMBLE(wordAddr, wordLen){
  const f = V.WDA61 && V['?A-TALKING'] && V['CONTEXT-ID#'] === 4;
  if (!f) return false;
  const v = (Math.abs(wordAddr * wordLen) % 0xFA);
  return v > V['COMM-OFF-SKILL'];
}
// (PHRASE>CT) @2407: PARSE words; SPECIAL placeholders; ?SCRAMBLE->A-WORD
function renderPhrase(text){
  V['LAST-LEN'] = text.length;
  const rawWords = text.split(/\s+/).filter(w => w.length);
  const out = [];
  let skipToCloseParen = false;
  let addr = 0x0b00;                       // pseudo LSCAN base
  for (let w of rawWords){
    addr += w.length + 1;
    if (skipToCloseParen){                 // >ENDOPTION @2210
      if (w.indexOf(')') >= 0){ skipToCloseParen = false;
        const rest = w.slice(w.indexOf(')') + 1); if (rest) out.push(rest); }
      continue;
    }
    // SPECIAL @2387: first char vs SPECIAL-CASE (only when CONTEXT-ID#>0)
    while (w.length && V['CONTEXT-ID#'] > 0){
      const c = w[0];
      if (c === '*'){ out.push(V['P-CAPT']); w = w.slice(1); }            // CNAME
      else if (c === '&'){ out.push('ISS'); out.push(V['P-SHIP']); w = w.slice(1); } // SNAME
      else if (c === '%'){ out.push(V['A-CAPT']); w = w.slice(1); }       // ANAME
      else if (c === '+'){ out.push(V['A-SHIP']); w = w.slice(1); }       // ASHIP
      else if (c === '/'){ for (const s of subjSplice()) out.push(s); w = w.slice(1); } // ?SUBJECT
      else if (c === '('){                                                // OPTION$
        if (V['P-QUES'] === 9){ skipToCloseParen = true; w = ''; }
        else w = w.slice(1);
      }
      else if (c === ')' || c === '#'){ w = w.slice(1); }                 // NO$
      else break;
    }
    if (!w.length) continue;
    if (skipToCloseParen) continue;
    if (qSCRAMBLE(addr, w.length)) w = aWord(w);
    out.push(w);
  }
  qOp({t:'words', words:out, color:CTCOLOR});
}

/* ====================================================================
   Instance-tree phrase search:
   ?LOCKED-OUT @1447, ?SPACE<>SUBJ @1517, FIND-SUBJECT @1535,
   FIND-PHRASE @1479, PHRASE-SEARCH @1567, PHRASE>CT @2445, DO-UA @1900.
   ==================================================================== */
function qLOCKED_OUT(subj){
  // subj WITHIN(10,12) -> {10,11}; 20/101 roll sets the lock bit
  if (subj >= 10 && subj < 12){
    if (RRND(0, 0x65) < 0x14) V['(LOCK-OUT)'] |= BIT(subj);
  }
  return (BIT(subj) & V['(LOCK-OUT)']) !== 0;
}
function qSPACE_NE_SUBJ(){
  const s = V.SUBJECT;
  return !((s >= 1 && s < 2) || s === 5);    // WITHIN(1,2) OR =5, NOT
}
function findSubjectNode(orig, code){
  return orig.subjects.find(s => s.code === code) || null;  // IFIND order
}
function FIND_SUBJECT(){
  let f = (findSubjectNode(CURORIG, V.SUBJECT) === null) || qLOCKED_OUT(V.SUBJECT);
  if (V['?A-TALKING'] && V['SPACIAL-CONTEXT'] === 2){
    f = f || qSPACE_NE_SUBJ();
  }
  if (!f) return;
  V.SUBJECT = 5;                              // IFIRST; IFIND 5; 5 SUBJECT !
}
function FIND_PHRASE(subjNode){
  // LEAST-USED=0x100; pick node with FC<LEAST-USED whose LP&POSTURE and
  // LSC&SPACIAL-CONTEXT both >0; scans in sibling order
  let leastUsed = 0x100, found = 0;
  for (const p of subjNode.phrases){
    if (p.fc < leastUsed
        && ((p.lp & (V.POSTURE & 0xff)) > 0)
        && ((p.lsc & V['SPACIAL-CONTEXT']) > 0)){
      V['(PHRASE)'] = p;
      leastUsed = p.fc;
      found = 1;
    }
  }
  return found;
}
function ORIGINATOR_C(){
  // @1030: open (ORIGINATOR); CTCOLOR from TC field (?MRC ignored)
  const tc = (CURORIG.originator.text_color || 0xFF) & 0x0F;
  CTCOLOR = EGA[tc];
}
const EGA = ['#000','#00a','#0a0','#0aa','#a00','#a0a','#a50','#aaa',
             '#555','#55f','#5f5','#5ff','#f55','#f5f','#ff5','#fff'];
function PHRASE_SEARCH(){
  V['(PHRASE)'] = null;
  ORIGINATOR_C();
  if (!CURORIG.subjects.length) return;       // ?CHILD
  FIND_SUBJECT();
  let node = findSubjectNode(CURORIG, V.SUBJECT);
  if (!node) return;                          // ?CHILD
  if (!FIND_PHRASE(node)){
    V.SUBJECT = 5;                            // fallback path @1584-1593
    FIND_SUBJECT();
    node = findSubjectNode(CURORIG, 5);
    if (node) FIND_PHRASE(node);
  }
}
function DO_UA(){
  // @1900: only when (ORIGINATOR)==(AORIGINATOR)
  const p = V['(PHRASE)'];
  let ua = p.ua & 0xFF; if (ua & 0x80) ua -= 0x100;   // +-@ sign extend
  if (CURORIG === AORIG){
    if (ua === 0x7F) TERMINATE();                     // ACTION-CASE 1
    else if (ua === -127) { /* DROP */ }
    else plusEDL(ua);                                 // ACTION-CASE 0
  }
}
function PHRASE_CT(){
  // @2445
  const p = V['(PHRASE)'];
  if (!p) return;
  DO_UA();
  p.fc = (p.fc + 1) & 0xFF;
  renderPhrase(p.text);
}

/* ====================================================================
   EDL machinery: +!EDL @1364, EDL>POSTURE @1305, N-POSTURE @1278,
   GET-PHRASE-LIMIT @1264 (#PHR bands @1216-1231), POSTURE-EFFECT @1158,
   P>AFIELD @1137.
   ==================================================================== */
function N_POSTURE(i){ return [2,4,8,16][i] !== undefined ? [2,4,8,16][i] : 1; }
function GET_PHRASE_LIMIT(){
  // OP# dw(20,10) FP# dw(15,10) NP# dw(10,5) HP# dw(7,4); default NULL(0,0)
  const bands = {1:[10,20], 2:[10,15], 4:[5,10], 8:[4,7]};
  const b = bands[V['A-POSTU'] & 0xff] || [0,0];
  V['#A-PHRASES-LIMIT'] = RRND(b[0], b[1]);
}
function EDL_POSTURE(){
  const o = AORIG.originator, e = V.EDL;
  const t = (e >= o.a_edl_threshold ? 1:0)
          + (e >= o.b_edl_threshold ? 1:0)
          + (e >= o.c_edl_threshold ? 1:0);
  const sd = V.WDA65 - V['A-STRENGTH'];
  const obseq = ((sd > 5) && (t === 3)) || ((t === 2) && (sd > 15));
  V['A-POSTU'] = N_POSTURE(t + (obseq ? 2 : 0));
  GET_PHRASE_LIMIT();
}
function plusEDL(n){
  V.EDL = Math.min(0x64, Math.max(0, V.EDL + n));
  EDL_POSTURE();
  V['P-SUBJECT'] = 0;
  // Mechan-goes-FRIENDLY special @1376: BASE-EDL:=1, EDL:=1 (permanent ally)
  if (V['ALIEN-RACE'] === 3 && (V['A-POSTU'] & 0xff) === 2){
    if (AORIG.originator.initial_edl !== 1){
      AORIG.originator.initial_edl = 1;
      sysLine('[MECHAN BASE-EDL := 1 -- Group 9 verified]');
    }
    V.EDL = 1;
  }
}
function P_AFIELD(){
  // @1137: case 2 -> FPE, 8 -> HPE, default -> OPE
  const o = AORIG.originator;
  switch (V['P-POSTURE']){
    case 2: return o.friendly_posture_effect | 0;
    case 8: return o.hostile_posture_effect | 0;
    default: return o.obsequious_posture_effect | 0;
  }
}
function POSTURE_EFFECT(){ return P_AFIELD(); }

/* ====================================================================
   Time words: SET-OK-TIME @1410, SET-TIRED-TIME @1432.
   ==================================================================== */
function SET_OK_TIME(){
  const base = V['LAST-LEN'] * 0x37;
  V['OK-TALK'] = TIME() + base + base * 2 * (V['?A-TALKING'] ? 1 : 0);
}
function SET_TIRED_TIME(){ V['TIRED-TIME'] = TIME() + 0x4E20; }

/* ====================================================================
   Originator context: A>ORIGINATOR @1048, P>ORIGINATOR @1069,
   !A-SUBJECT @1126, DELTA-YES/NO @1098/1112.
   ==================================================================== */
function A_ORIGINATOR(){
  CURORIG = AORIG;
  V.POSTURE = V['A-POSTU'];
  V.SUBJECT = V['A-SUBJECT'];
  V['?A-TALKING'] = 1;
}
function P_ORIGINATOR(){
  CURORIG = PCAPT;
  V.POSTURE = V['P-POSTURE'];
  V.SUBJECT = V['P-SUBJECT'];
}
function DELTA_YES(){ const q = V['A-QUES']; if (!q) return 0;
  let d = q.dedly; return d; }
function DELTA_NO(){ const q = V['A-QUES']; if (!q) return 0;
  let d = q.dedln; return d; }

/* ====================================================================
   Predicates -- exact binary semantics.
   ==================================================================== */
const qP_HAILED = () => V.HAILER === 1;                         // @3384
const qA_HAILED = () => V.HAILER === 2;                         // @3394
const qTIRED_OF_WAITING = () => V['TIRED-TIME'] < TIME();       // @3404
const qWANT_TO_TALK = () => V['OK-TALK'] < TIME();              // @3418 (binary: time check!)
function qOK_TO_TALK(){                                          // @3251 (binary: the dice)
  let f = (RRND(0, 0x64) < V['%TALK']) && (RRND(0, 4) === 0);
  f = f && (AORIG.subjects.length > 0);                          // ?CHILD
  f = f || qOBSEQUIOUS();
  f = f && (V['#VESS'] > 0);
  if (!f) V['OK-TALK'] = Math.max(V['OK-TALK'], TIME() + 0x32);
  return f;
}
const qREPEAT = () => V['#A-HAILS'] < 3;                        // @3291
const qP_STATEMENT = () => (V['P-SUBJECT'] & 0xff) === 0x0D;    // @3432
const qWAS_QUESTIONED = () => V['P-QUES'] !== 0;                // @3442
const qNEW_POSTURE = () => (V['P-POSTURE'] & V['P-POSTURES']) === 0; // @3452
const q3SHIPS = () => V['#VESS'] < 3;                           // @3462
const qIN_COMM = () =>                                           // @3474
  (((V['#P-PHRASES'] & 0xff) > 0) || ((V['#A-PHRASES'] & 0xff) > 0))
  && !V.TERMINA && !!V['?COMM-BTNS'];
const qTERMINATED = () => !!V.TERMINA || qFIGHT();              // @3491
const qALIEN_RACE_6 = () => V['ALIEN-RACE'] === 6;              // @3503
const WDCD7 = (n) => n === (V['A-POSTU'] & 0xff);               // @1353
const qOBSEQUIOUS = () => WDCD7(1);
const qFRIENDLY  = () => WDCD7(2);
const qNEUTRAL   = () => WDCD7(4);
const qHOSTILE   = () => WDCD7(8);
const qFIGHT     = () => WDCD7(16);
const TALKATIVENESS = () => V['%TALK'] !== 0;                   // @3177
const qTIRED_OF_TALKING = () =>                                  // @3187
  !(V['#A-PHRASES'] < V['#A-PHRASES-LIMIT']);
function qMAKE_STATEMENT(){                                      // @3513 (side effects!)
  const thr = (V['ALIEN-RACE'] === 3) ? 0x46 : 0x1E;
  V['A-SUBJECT'] = ((RRND(0, 0x64) < thr) ? 1 : 0) + 0x0D;       // 14=QUESTION, 13=STATEMENT
  A_ORIGINATOR();
  PHRASE_SEARCH();
  return V.SUBJECT !== 0x0E;
}
const qCAN_SURRENDER = () =>                                     // @3539
  !!(AORIG.originator.surrender) && V['SPACIAL-CONTEXT'] === 1;
const WEA24 = () =>                                              // @3553 (?SURRENDER)
  (qIN_COMM() && qCAN_SURRENDER() && qOBSEQUIOUS()) || !!V['?HAS-SURRENDERED'];
const WEA36 = () => qOBSEQUIOUS() && !qCAN_SURRENDER();          // @3568
// Player-ship change-flag predicates @3330-3377 (WD9CA bits, one-shot)
const qSHIELDS_UP = () => !!V.shieldsUp;
function qSHIELDS_FLAG(){ const f = V.shieldFlagBit; V.shieldFlagBit = 0; return !!f; }
const qWEAPON_ARMED = () => !!V.weaponsArmed;
function qWEAPON_FLAG(){ const f = V.weaponFlagBit; V.weaponFlagBit = 0; return !!f; }
// <AUX> random gates @3200-3244
function WE80E(){ return ((RRND(0, 0x5DC) === 0) || (V['SPACIAL-CONTEXT'] === 2))
                  && (V['#VESS'] > 0) && (V.AVCNT < 0x14); }
function WE83A(){ return (RRND(0, 0x64) === 0) && (V['#VESS'] > 0); }
function WE850(){ return RRND(0, Math.max(1, Math.floor(0x32 / (V['#VESS'] * 2 + 1)))) === 0; }
const WE7BE = () => [1,2,3,6,7,8,9,21].includes(V['ALIEN-RACE']); // (?RACE) @3072
const WDA37 = 1, WDA3B = 1;   // shield/weapon expert enables (constants)

/* ====================================================================
   EDL delta words @2496-2647
   ==================================================================== */
function p5EDL(){ plusEDL(5); }                                  // +5>EDL
function WE4DC(){ plusEDL(-5); }
function WE4E6(){ plusEDL(10); }
function WE4F0(){ plusEDL(-10); }
function p49EDL(){                                               // +4/9>EDL @2540
  const h = V['#A-HAILS'];
  plusEDL(h * h * ((h >= 2 && h < 4) ? 1 : 0));
}
function WE514(){ plusEDL(0x64); }                               // 100>EDL
function YES_EDL(){ plusEDL(DELTA_YES()); }
function NO_EDL(){ plusEDL(DELTA_NO()); }
function NEW_POSTURE_EDL(){                                      // @2592
  plusEDL(POSTURE_EFFECT());
  V['P-POSTURES'] |= V['P-POSTURE'];
}
function RESPOND_EDL(){ plusEDL(POSTURE_EFFECT()); V['?P-RESPOND'] = 0; } // @2610
function STATEMENT_EDL(){                                        // @2623
  const div = Math.max(1, V['#P-PHRASES'] & 0xff);
  plusEDL(Math.trunc(POSTURE_EFFECT() / div));
}
function WE562(){                                                // @2636 (?NEW-QUESTION effect)
  if (!V['P-STRENGTH']) return;
  const div = Math.max(1, V['#P-PHRASES'] & 0xff);
  plusEDL(Math.trunc(Math.trunc(POSTURE_EFFECT() / div) / 2));
  V['P-STRENGTH'] = 0;
}

/* ====================================================================
   T% words @2654-2780
   ==================================================================== */
function getTpct(){ return AORIG.originator.talkativeness & 0xff; }  // @T%
function nTALK(n, d){ V['%TALK'] = Math.min(0x64, Math.trunc(getTpct() * n / d)); } // #!%TALK
const T15 = () => nTALK(3,2), T2 = () => nTALK(2,1), T25 = () => nTALK(5,2),
      T1 = () => nTALK(1,1), T05 = () => nTALK(1,2);
const T70 = () => { V['%TALK'] = 0x46; }, T100 = () => { V['%TALK'] = 0x64; },
      T0 = () => { V['%TALK'] = 0; };

/* ====================================================================
   Comm actions: TERMINATE @1852, !A-SUBJECT+ @2477, HAIL @2921,
   RESPOND @2952, ANSWER @2969, STATEMENT @2986, QUESTION @3001,
   TIRED-OF-WAITING @3031, TIRED-OF-TALKING @3047, WE780 @3059.
   ==================================================================== */
function TERMINATE(){ V.TERMINA = 1; V['%TALK'] = 0; }
function CAPT_(){ qOp({t:'line', text:'CAPTAIN,', color:'#fff'}); }
function WECA9(){ qOp({t:'line', text:'TRANSMITTING:', color:'#5cc8ff'}); }
function StoreA_SUBJECT_plus(n){
  // @2477: CTINIT; 'RECEIVING:'; 500 MS; !A-SUBJECT; A>ORIGINATOR;
  //        PHRASE-SEARCH; PHRASE>CT
  qOp({t:'line', text:'RECEIVING:', color:'#f2c97f'});
  qOp({t:'delay', ms:0x1F4});
  V['A-SUBJECT'] = n;
  A_ORIGINATOR();
  PHRASE_SEARCH();
  PHRASE_CT();
}
function HAIL_(){
  V.TERMINA = 0;
  StoreA_SUBJECT_plus(1);
  V['#A-HAILS'] += 1;
  SET_TIRED_TIME();
  SET_OK_TIME();
  V.HAILER = 2;
  p49EDL();
  refreshUI();
}
function RESPOND_(){
  V.TERMINA = 0;
  StoreA_SUBJECT_plus(2);
  V['#A-PHRASES'] += 1;
  SET_OK_TIME();
}
function ANSWER_(){
  StoreA_SUBJECT_plus(V['P-QUES']);
  V['#A-PHRASES'] += 1;
  SET_OK_TIME();
  V['P-QUES'] = 0;
}
function STATEMENT_(){
  StoreA_SUBJECT_plus(0x0D);
  V['#A-PHRASES'] += 1;
  SET_OK_TIME();
}
function QUESTION_(){
  StoreA_SUBJECT_plus(0x0E);
  V['A-QUES'] = V['(PHRASE)'];
  V['#A-PHRASES'] += 1;
  SET_TIRED_TIME();
  SET_OK_TIME();
  V['?WAITING-FOR-ANSWER'] = 1;
  BTN = 'yn';                                  // .BTN-TEXT 10
  V['#A-HAILS'] = 1;
}
function TIRED_OF_WAITING_(){
  StoreA_SUBJECT_plus(6);
  SET_TIRED_TIME();
  SET_OK_TIME();
  V['#A-HAILS'] += 1;
}
function TIRED_OF_TALKING_(){
  StoreA_SUBJECT_plus(0x0F);
  TERMINATE();
}
function WE780(){ V['?HAS-SURRENDERED'] = 1; V.TERMINA = 0;
  sysLine('[ALIEN HAS SURRENDERED]'); }
// <AUX> actions @2810-2913
function RAISE_SHIELDS(){ V['?A-SHIELDS-UP'] = 1; CAPT_(); qOp({t:'line',text:"THEY'VE RAISED THEIR SHIELDS.",color:'#fff'}); }
function LOWER_SHIELDS(){ V['?A-SHIELDS-UP'] = 0; CAPT_(); qOp({t:'line',text:"THEY'VE LOWERED THEIR SHIELDS.",color:'#fff'}); }
function ARM_WEAPONS(){ V['?A-WEAP'] = 1; CAPT_(); qOp({t:'line',text:"THEY'VE ARMED THEIR WEAPONS.",color:'#fff'}); }
function DISARM_WEAPONS(){ V['?A-WEAP'] = 0; CAPT_(); qOp({t:'line',text:"THEY'VE DIS-ARMED THEIR WEAPONS.",color:'#fff'}); }
function CALL_FOR_SHIPS(){ V['?CALLED'] = 1; CAPT_(); qOp({t:'line',text:"I'M PICKING UP AN ALIEN DISTRESS CALL.",color:'#fff'}); }
function SHIPS_ARRIVE(){ V['#VESS'] += 1; V.AVCNT += 1; V['?CALLED'] = 0; CAPT_(); qOp({t:'line',text:'MORE ALIEN SHIPS HAVE WARPED IN.',color:'#fff'}); }
function SCAN_PLAYER(){ V['?SCANNED'] = 1; CAPT_(); qOp({t:'line',text:"WE'RE BEING SCANNED.",color:'#fff'}); }

/* ====================================================================
   THE EXPERT SYSTEM -- runtime from common/rule.c (the REAL evaluator;
   the inline rule blocks in the COMM-OV decompile are just the
   decompiler's static rendering of the rule tables).

   DISTRACT @rule.c:212  -- fill CFLGARR (condition cache) with UNKNOWN
   EXECUTE-RULE @226     -- per condition: use cached value if known,
                            else evaluate predicate ONCE and cache it;
                            bail at first mismatch; fire action if all hold
   EXPERT @293           -- iterate rules; FIRST rule that fires STOPS the
                            pass (LEAVE) and is PROMOTED: swapped with the
                            rule at half its index (self-organizing order)

   Consequences faithfully reproduced here:
   * Each predicate evaluates AT MOST ONCE per expert pass; all rules in
     the pass share the cached result (so ?MAKE-STATEMENT's dice roll is
     shared by the STATEMENT and QUESTION rules -- this is what makes
     Mechan's 70% question bias actually work).
   * One action max per expert per pass.
   * Rule order self-organizes at runtime via promotion.
   ==================================================================== */
function makeExpert(ruleDefs){
  const conds = [];
  function condIdx(fn){
    let i = conds.indexOf(fn);
    if (i < 0){ conds.push(fn); i = conds.length - 1; }
    return i;                                   // ?INDEX @rule.c:366
  }
  const rules = ruleDefs.map(r => ({
    conds: r.c.map(([fn, exp]) => [condIdx(fn), exp ? 1 : 0]),
    action: r.a,
  }));
  return { conds, rules, cflg: new Array(conds.length).fill(0xFF) };
}
function DISTRACT(ex){ ex.cflg.fill(0xFF); }     // @rule.c:212
function EXECUTE_RULE(ex, rule){                 // @rule.c:226
  for (const [ci, exp] of rule.conds){
    let v = ex.cflg[ci];
    if (v === 0xFF){
      v = ex.conds[ci]() ? 1 : 0;                // evaluate once, cache
      ex.cflg[ci] = v;
    }
    if (v !== exp) return false;                 // mismatch -> LEAVE
  }
  rule.action();
  return true;
}
function RUN_EXPERT(ex){                         // EXPERT runtime @rule.c:293
  DISTRACT(ex);
  for (let i = 0; i < ex.rules.length; i++){
    if (EXECUTE_RULE(ex, ex.rules[i])){
      const j = i >> 1;                          // promote toward front
      const t = ex.rules[j]; ex.rules[j] = ex.rules[i]; ex.rules[i] = t;
      return true;
    }
  }
  return false;
}

/* Condition closures -- shared identities so the cache works exactly
   like CONDARR/?INDEX (same word => same condition slot). */
const cHAS_SURR  = () => !!V['?HAS-SURRENDERED'];
const cWAITING   = () => !!V['?WAITING-FOR-ANSWER'];
const cP_RESPOND = () => !!V['?P-RESPOND'];
const cFIRED     = () => !!V['?FIRED-WEAPONS'];
const cNEWQ      = () => !!V['P-STRENGTH'];      // binary's ?NEW-QUESTION flag
const cA_SHIELDS = () => !!V['?A-SHIELDS-UP'];
const cA_WEAP    = () => !!V['?A-WEAP'];
const cCALLED    = () => !!V['?CALLED'];
const cSCANNED   = () => !!V['?SCANNED'];
const cTRUE      = () => 1;                      // WDA37 / WDA3B enables

let EX = null;
function buildExperts(){
  // Rule tables in DECLARED order (initial RULEARR order). Promotion
  // mutates the order per encounter at runtime.
  const EDL = makeExpert([
    {c:[[qSHIELDS_FLAG,1],[qSHIELDS_UP,1]],                       a:p5EDL},
    {c:[[qSHIELDS_FLAG,1],[qSHIELDS_UP,0]],                       a:WE4DC},
    {c:[[qWEAPON_FLAG,1],[qWEAPON_ARMED,1]],                      a:WE4E6},
    {c:[[qWEAPON_FLAG,1],[qWEAPON_ARMED,0]],                      a:WE4F0},
    {c:[[qP_HAILED,1],[qNEW_POSTURE,1]],                          a:NEW_POSTURE_EDL},
    {c:[[qP_STATEMENT,1]],                                        a:STATEMENT_EDL},
    {c:[[qWAS_QUESTIONED,1],[cNEWQ,1]],                           a:WE562},
    {c:[[cP_RESPOND,1]],                                          a:RESPOND_EDL},
    {c:[[cFIRED,1],[qIN_COMM,0]],                                 a:WE514},
  ]);
  const TALK = makeExpert([
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qFRIENDLY,1],[qP_HAILED,0]], a:T15},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qFRIENDLY,1],[qP_HAILED,1]], a:T2},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qNEUTRAL,1],[qP_HAILED,0]],  a:T1},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qNEUTRAL,1],[qP_HAILED,1]],  a:T15},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qHOSTILE,1],[qP_HAILED,0]],  a:T05},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qHOSTILE,1],[qP_HAILED,1]],  a:T1},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qFIGHT,1]],                  a:T0},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qOBSEQUIOUS,1],[qP_HAILED,0]],a:T2},
    {c:[[qIN_COMM,0],[qTERMINATED,0],[qOBSEQUIOUS,1],[qP_HAILED,1]],a:T25},
    {c:[[qIN_COMM,1],[qCAN_SURRENDER,1],[qTIRED_OF_TALKING,0]],    a:T70},
    {c:[[qIN_COMM,1],[qOBSEQUIOUS,0],[qTIRED_OF_TALKING,0]],       a:T70},
    {c:[[qIN_COMM,1],[qTIRED_OF_TALKING,1]],                       a:T0},
    {c:[[qIN_COMM,0],[qTERMINATED,1],[qOBSEQUIOUS,0]],             a:T0},
    {c:[[qIN_COMM,0],[qTERMINATED,1],[qCAN_SURRENDER,0]],          a:T0},
    {c:[[qIN_COMM,0],[qTERMINATED,1],[qOBSEQUIOUS,1],[qCAN_SURRENDER,1],[cHAS_SURR,0]], a:T100},
  ]);
  const AUX = makeExpert([
    {c:[[cTRUE,1],[cA_SHIELDS,0],[qFRIENDLY,0],[WEA24,0],[qALIEN_RACE_6,0]], a:RAISE_SHIELDS},
    {c:[[cA_SHIELDS,1],[qFRIENDLY,1]],                             a:LOWER_SHIELDS},
    {c:[[cA_SHIELDS,1],[WEA24,1]],                                 a:LOWER_SHIELDS},
    {c:[[cTRUE,1],[cA_WEAP,0],[qFRIENDLY,0],[qNEUTRAL,0],[qOBSEQUIOUS,0],[WEA24,0]], a:ARM_WEAPONS},
    {c:[[cA_WEAP,1],[qHOSTILE,0],[qFIGHT,0],[qOBSEQUIOUS,0]],      a:DISARM_WEAPONS},
    {c:[[cA_WEAP,1],[WEA24,1]],                                    a:DISARM_WEAPONS},
    {c:[[WE80E,1],[cCALLED,0],[WE7BE,1],[q3SHIPS,1],[qFRIENDLY,0],[qNEUTRAL,0],[WEA24,0]], a:CALL_FOR_SHIPS},
    {c:[[cCALLED,1],[WE850,1]],                                    a:SHIPS_ARRIVE},
    {c:[[qWANT_TO_TALK,1],[WE7BE,1],[WE83A,1],[cSCANNED,0]],       a:SCAN_PLAYER},
    {c:[[cHAS_SURR,0],[WEA24,1]],                                  a:WE780},
  ]);
  const COMM = makeExpert([
    {c:[[qIN_COMM,0],[qP_HAILED,0],[qWANT_TO_TALK,1],[qOK_TO_TALK,1],
        [qA_HAILED,0],[cHAS_SURR,0],[WEA36,0]],                    a:HAIL_},
    {c:[[qIN_COMM,0],[qA_HAILED,1],[qWANT_TO_TALK,1],[qOK_TO_TALK,1],
        [qTIRED_OF_WAITING,1],[qREPEAT,1],[cHAS_SURR,0],[WEA36,0]],a:HAIL_},
    {c:[[qIN_COMM,0],[qP_HAILED,1],[qWANT_TO_TALK,1],[qOK_TO_TALK,1],
        [cHAS_SURR,0],[WEA36,0]],                                  a:RESPOND_},
    {c:[[qIN_COMM,1],[qWANT_TO_TALK,1],[qWAS_QUESTIONED,0],[qOK_TO_TALK,1],
        [qMAKE_STATEMENT,1],[cWAITING,0],[qTIRED_OF_TALKING,0]],   a:STATEMENT_},
    {c:[[qIN_COMM,1],[qWANT_TO_TALK,1],[qWAS_QUESTIONED,0],[qOK_TO_TALK,1],
        [qMAKE_STATEMENT,0],[cWAITING,0],[qTIRED_OF_TALKING,0]],   a:QUESTION_},
    {c:[[qIN_COMM,1],[cWAITING,1],[qWANT_TO_TALK,1],
        [qTIRED_OF_WAITING,1],[qREPEAT,1]],                        a:TIRED_OF_WAITING_},
    {c:[[qIN_COMM,1],[qWAS_QUESTIONED,1],[qWANT_TO_TALK,1],
        [qTIRED_OF_TALKING,0]],                                    a:ANSWER_},
    {c:[[qIN_COMM,1],[qTIRED_OF_TALKING,1],[qWANT_TO_TALK,1],
        [cWAITING,0]],                                             a:TIRED_OF_TALKING_},
    {c:[[qIN_COMM,1],[TALKATIVENESS,0],[qTIRED_OF_TALKING,0]],     a:TERMINATE},
  ]);
  EX = { EDL, TALK, AUX, COMM };
}

function EDL_AUX(){       // @4550
  if (!(V['#VESS'] || V['?CALLED'])) return;
  RUN_EXPERT(EX.AUX);
  RUN_EXPERT(EX.EDL);
}
function COMM_EXPERTS(){  // @4570
  if (V['#VESS'] || V['?CALLED']){
    EDL_AUX();
    RUN_EXPERT(EX.TALK);
    RUN_EXPERT(EX.COMM);
  }
  V['?A-TALKING'] = 0;    // ?A-TALKING OFF -- end of every pass
}

/* ====================================================================
   Player words: P-PHRASE @4219, >P-POSTURE @4325 (WED72 db 02 08 01),
   (>?) @4347, >QUESTION @4374, >STATEMENT @4400, >CM @4413,
   >YES @4437, >NO @4451, >IMPATIENT @4465, >TERMINATE @4476,
   >Y/N @4487, >HAIL @4511, >RESPOND @4531, COMMUNICATE @4832.
   ==================================================================== */
function P_PHRASE(){
  WECA9();
  P_ORIGINATOR();
  PHRASE_SEARCH();
  PHRASE_CT();
  if ((V['P-SUBJECT'] & 0xff) !== 1) V['#P-PHRASES'] += 1;
  SET_OK_TIME();
}
const WED72 = [2, 8, 1];                       // FRIENDLY, HOSTILE, OBSEQUIOUS
function gtP_POSTURE(cont){
  BTN = 'posture';
  postureCont = (btn) => {
    V['P-POSTURE'] = WED72[btn] || 2;
    BTN = qIN_COMM() ? 'menu' : 'hail';
    cont();
    refreshUI();
  };
  refreshUI();
}
function QUES_CASE(btn){                       // (>?) @4347
  switch (btn){ case 0: return 7; case 1: return 8;
                case 2: return 10; case 3: return 11; default: return 9; }
}
function gtQUESTION(){                         // @4374
  BTN = 'subjects';
  postureCont = (btn) => {
    V['P-STRENGTH'] = 1;                       // binary's ?NEW-QUESTION flag
    V['P-QUES'] = QUES_CASE(btn);
    V['P-SUBJECT'] = 0x0E;
    P_PHRASE();
    BTN = 'menu';
    refreshUI();
  };
  refreshUI();
}
function gtSTATEMENT(){ V['P-SUBJECT'] = 0x0D; P_PHRASE(); }
function gtCM(btn){                            // @4413
  switch (btn){
    case 0: gtSTATEMENT(); break;
    case 1: gtQUESTION(); break;
    case 2: gtP_POSTURE(()=>{}); break;
    default: TERMINATE(); break;
  }
}
function gtYES(){ YES_EDL(); WECA9(); renderPhrase('YES.'); }
function gtNO(){ NO_EDL(); WECA9(); renderPhrase('NO.'); }
function gtIMPATIENT(){ plusEDL(2 * (V['A-POSTU'] & 0xff)); }
function gtTERMINATE(){ gtIMPATIENT(); TERMINATE(); }
function gtYN(sel){                            // @4487
  switch (sel){ case 0: gtYES(); break; case 1: gtNO(); break;
                case 2: gtTERMINATE(); break; default: gtIMPATIENT(); break; }
}
function gtHAIL(){                             // @4511
  gtP_POSTURE(() => {
    V['P-SUBJECT'] = 1;
    P_PHRASE();
    V.HAILER = 1;
  });
}
function gtRESPOND(){                          // @4531
  gtP_POSTURE(() => {
    V['P-SUBJECT'] = 2;
    P_PHRASE();
    V['?P-RESPOND'] = 1;
    V['#A-HAILS'] = 0;
  });
}
function COMMUNICATE(){                        // @4832
  if (V.HAILER !== 2) gtHAIL(); else gtRESPOND();
}

/* ====================================================================
   Main loops: CL1 @4918 (pre-comm) and COMM-LOOP2 @4770 (in-comm).
   COMM-EXPERTS runs every pass in LOOP2; in CL1 it runs via the
   encounter's EXTERNAL-EVENTS hook (same effect: every tick).
   Tick = 66 ms (~15 Hz 8086 main loop).
   ==================================================================== */
function enterLoop2(){
  LOOP = 2;
  BTN = V['?WAITING-FOR-ANSWER'] ? 'yn' : 'menu';
  SA_PENDING = true;                            // 'XCOMM MODULE: species SAs
  refreshUI();
}
function exitLoop2(){
  V['#A-PHRASES'] = 0;
  V['#P-PHRASES'] = 0;
  V.HAILER = 0;
  LOOP = 1;
  BTN = 'hail';
  sysLine('COMMUNICATIONS HAVE BEEN TERMINATED');
  refreshUI();
}
function mainTick(){
  if (!V) return;
  if (RENDERING) return;                        // .TTY blocks the loop
  if (BTN === 'posture' || BTN === 'subjects') return;  // >BUTTON modal
  if (saYN || vprobe) return;                   // XY/N modal (COMMSPEC)
  syncShipPanel();
  if (LOOP === 2 && SA_PENDING && qWANT_TO_TALK()){
    SA_PENDING = false;
    runSpecialActions();                        // (XCOMM): WF4DE-gated DO-SA
    refreshUI();
    return;
  }
  COMM_EXPERTS();
  if (LOOP === 1){
    if ((V['#P-PHRASES'] | V['#A-PHRASES']) && AORIG) enterLoop2();
  } else if (LOOP === 2){
    // COMM-LOOP2 forced-impatient branch @4786-4806
    if (V['?WAITING-FOR-ANSWER'] && qTIRED_OF_WAITING() && !qREPEAT()){
      V['?WAITING-FOR-ANSWER'] = 0;
      CAPT_();
      gtYN(3);                                  // THIS-BUTTON + 3 -> >IMPATIENT
      V['#A-HAILS'] = 0;
      BTN = 'menu';
    }
    if (qTERMINATED()) exitLoop2();
  }
  refreshUI();
}

/* ====================================================================
   COMMSPEC-OV special actions (SA-CASE @1815, DO-SA @1777) +
   VPROBE# math gate @743 / XY/N @976.
   ==================================================================== */
function readShip(){
  return {
    thrynn: document.getElementById('crewThrynn').checked,
    elowan: document.getElementById('crewElowan').checked,
    human: document.getElementById('crewHuman').checked,
    stone: document.getElementById('hasStone').checked,
    egg: document.getElementById('hasEgg').checked,
    plutonium: document.getElementById('hasPlutonium').checked,
    elanIntact: document.getElementById('elanIntact').checked,
    energy: parseInt(document.getElementById('energy').value) || 0,
  };
}
function saSay(text){
  qOp({t:'line', text:'RECEIVING:', color:'#f2c97f'});
  qOp({t:'delay', ms:0x1F4});
  ORIGINATOR_C_alien();
  renderPhrase(text);
  V['LAST-LEN'] = text.length;
  SET_OK_TIME();
}
function ORIGINATOR_C_alien(){
  const tc = (AORIG.originator.text_color || 0xFF) & 0x0F;
  CTCOLOR = EGA[tc];
}
function saXYN(yesDelta, noDelta, cont){
  // XY/N @976: TIRED-TIME = TIME + 0xEA60 (60 s); Y/N buttons; result
  // applies yes/no delta via +!EDL.
  V['TIRED-TIME'] = TIME() + 0xEA60;
  BTN = 'yn';
  saYN = (yes) => {
    saYN = null;
    if (yes){ plusEDL(yesDelta); } else { plusEDL(noDelta); }
    cont(yes);
    BTN = 'menu';
    refreshUI();
  };
  refreshUI();
}
function runSpecialActions(){
  const ship = readShip();
  const race = V['ALIEN-RACE'];
  const chain = [];
  if (race === 1){            // SA-ELOWAN @1746: WF130 WEDA7 WEDDB WF174
    if (!ship.elanIntact){
      saSay('THOU HAST DONE A DEED MOST UNTHINKABLY FOUL. THOU HAST DESTROYED ELAN, THE SACRED PLANET OF OUR YOUNG AND THEREBY HAST THOU ALL BUT DESTROYED THE ELOWAN. TRULY ART THOU MORE VILE EVEN THAN THE THRYNN. WE ARE NOW AND FOREVER MORTAL ENEMIES.');
      plusEDL(0x64); AORIG.originator.initial_edl = 0x64; return;
    }
    if (ship.thrynn && (V['A-POSTU'] & 0xff) > 1){
      saSay('WE DOST DETECT THE PRESENCE OF ACCURSED THRYNN ABOARD THY VESSEL. WE WOULDST HAVE NO DEALINGS WITH THEE, FRIENDS OF OUR ENEMIES.');
      return;
    }
    if ((V['A-POSTU'] & 0xff) === 2){
      saSay('IS THINE NEED FOR ENERGY DIRE?');
      saXYN(0, 0, (yes) => {
        if (yes){
          if (ship.energy >= 200){
            saSay("SCANNERS OF OURS SHOW THAT THOU HAST 20 ARTH UNITS AT LEAST. THY NEED DOES NOT SEEM DIRE. THOU WOULD'ST SPEAK FALSELY AND TAKE ADVANTAGE ON US.");
            plusEDL(8);
          } else {
            saSay('WE GIVE UNTO THEE, FRIENDS OF THE ELOWAN, 15 ARTH UNITS OF FUEL.');
          }
        }
      });
    }
    return;
  }
  if (race === 7){            // SA-THRYNN @1751
    if (ship.elowan && (V['A-POSTU'] & 0xff) > 1){
      saSay('SSSO YOU ARRRE FRIENDSS WITHH THE ELLLOWANN. OURR SCANNERSSS SSHOW THEY ARRE ABOARRD YOURR SSHIP. MOSSST RREGRRETABLE.');
      return;
    }
    if (ship.plutonium){
      saSay('WE DETTECT YOU ARE CARRRYING SSOME PLLLUTONIUM. WE WILLL PAYY WELLL FOR THISSS. LET USS SSAY 84 UNITSS OF ENERGY CRYSTALSSS. AGREED?');
      saXYN(0, 5, () => {});
      return;
    }
    if ((V['A-POSTU'] & 0xff) === 2){
      saSay('TO DEMONSSTRATTE OUR GOOD WILLL WE WILLL SSSELL YOU A DEVICCE THAT WILLL MAKE YOUR SSSHIP INVULLLNERRABLE. THE COSST ISS ONLY 30 OF YOUR ENERGY CRYSTALSSS. DO YOU WISH TO PURRCHASSE THISS?');
      saXYN(0, 0, (yes) => {
        if (yes){
          if (ship.energy >= 30) saSay('(TRANSACTION COMPLETE)');
          else { saSay('YOU DO NOTT HAVE ENOUGHHH. DO NNOT TRYY TO DECEIVVE USSS.'); plusEDL(5); }
        } else saSay('VERY WELLLL.');
      });
    }
    return;
  }
  if (race === 8){            // SA-VELOX @1756: CRYSTAL-ORB WEF36 WF1D2
    if (ship.egg && (V['A-POSTU'] & 0xff) > 1){
      saSay('OUR SCANNER IS SHOW YOU ARE HAVE MOST PRECIOUS SMALL EGG OF VELOXI GRAND LOVELY. YOU ARE RETURN IMMEDIATELY, OR VELOXI IS DECLARING WAR. AGREEING?');
      saXYN(0, 0, (yes) => {
        if (!yes){ V.EDL = 0x64; AORIG.originator.initial_edl = 0x64; EDL_POSTURE(); }
      });
      return;
    }
    if (ship.stone && (V['A-POSTU'] & 0xff) > 1){
      saSay('OUR SCANNER ARE SHOW YOU IS HAVE FOCUSING STONE OF VELOXI. YOU IS IMMEDIATELY GIVING TO VELOXI. AGREEING?');
      saXYN(-40, 50, () => {});                // @WEF36: yes -40, no +50
      return;
    }
    if ((V['A-POSTU'] & 0x0C) && ship.energy >= 40){
      const trib = (V['A-POSTU'] & 0xff) === 8 ? 9 : 3;
      saSay('THE YOU ALIENS TRESPASSING IN OURS THE SPACE. MOST GRACIOUS GROSSNESS OF AUGUST QUEEN PERHAPS FORGIVING IF YOU ARE PAY TRIBUTE OF ' + trib + ' ARTH ENERGY CRYSTALS RIGHT AWAY, BY JOVE. AGREEING?');
      saXYN(0, 30, () => {});
    }
    return;
  }
  if (race === 3){            // SA-MECHAN @1761: WEE17 (no humans aboard)
    if (!ship.human){
      saSay('WE DO NOT DETECT THE PRESENCE OF ANY HUMAN LIFEFORMS ABOARD YOUR VESSEL. WE THEREFORE CONCLUDE YOU CANNOT BE GROUP 9.');
      plusEDL(30);
    }
    return;
  }
  if (race === 10){           // SA-VPROBE @1766: VPROBE# math gate @743
    saSay('PROBE INTERROGATION SEQUENCE. RESPOND CORRECTLY OR BE DENIED.');
    vprobe = { round: 0 };
    vprobeRound();
    return;
  }
  if (race === 21){           // WF47F @1771: police WF414 -> WF3A2
    saSay("OKAY, BUDDY. LET'S SEE YOUR SECURITY CODE.");
    saSay('ALL YOUR ASSETS AT STARPORT HAVE BEEN SEIZED. YOUR SHIP WILL BE IMPOUNDED. WE HAVE REMOTELY DISABLED YOUR ENGINES. ANY ATTEMPT AT RESISTANCE WILL BE MET WITH FORCE. DO YOU AGREE TO COME ALONG PEACEFULLY?');
    saXYN(0, 0x64, (yes) => {
      if (yes) sysLine('CREW ARRESTED -- GAME OVER');
    });
  }
}
function vprobeRound(){
  vprobe.round += 1;
  vprobe.N = RRND(1, 0x64);                    // @761
  V['TIRED-TIME'] = TIME() + 0x3A98;           // 15 s per round @781
  qOp({t:'line', text: String(vprobe.N) + '?', color:'#5cc8ff'});
  BTN = 'yn';
  refreshUI();
}
function vprobeAnswer(yes){
  const correct = (yes === (vprobe.N % 6 === 0));   // @807-812
  if (!correct){
    qOp({t:'line', text:'PERMISSION TO ORBIT DENIED.', color:'#f55'});
    vprobe = null; TERMINATE(); refreshUI(); return;
  }
  if (vprobe.round >= 6){
    qOp({t:'line', text:'PERMISSION TO ORBIT GRANTED.', color:'#5f5'});
    vprobe = null; TERMINATE(); refreshUI(); return;
  }
  vprobeRound();
}

/* ====================================================================
   INIT: INIT_GCOMM @5131, INIT_ACOMM @5006, WF27A @5048.
   ==================================================================== */
function INIT_GCOMM(){
  V['(LOCK-OUT)'] = 0; V['P-STRENGTH'] = 0; V['?SCANNED'] = 0;
  V['?CALLED'] = 0; V['?P-RESPOND'] = 0; V['P-POSTURES'] = 0;
  V['?FIRED-WEAPONS'] = 0; V['?WAITING-FOR-ANSWER'] = 0;
  V.HAILER = 0; V['#P-PHRASES'] = 0; V['P-SUBJECT'] = 0;
  V['P-QUES'] = 0; V['?HAS-SURRENDERED'] = 0;
  // P-RACES bitmask from crew (sim mapping matching COMMSPEC checks:
  // bit0 human / bit2 thrynn / bit3 elowan)
  const ship = readShip();
  V['P-RACES'] = (ship.human ? 1 : 0) | (ship.thrynn ? 4 : 0) | (ship.elowan ? 8 : 0);
}
function INIT_ACOMM(species){
  AORIG = species;
  V['OK-TALK'] = TIME();
  V.TERMINA = 0;
  V['A-SUBJECT'] = 0x0E;
  V['#A-PHRASES'] = 0;
  V['#A-HAILS'] = 0;
  V['%TALK'] = species.originator.talkativeness & 0xff;
  V.EDL = species.originator.initial_edl & 0xff;
  plusEDL((qSHIELDS_UP() ? 1 : 0) * 5);   // @5030 (also consumes flag)
  V.shieldFlagBit = 0;
  plusEDL((qWEAPON_ARMED() ? 1 : 0) * 10);
  V.weaponFlagBit = 0;
  EDL_POSTURE();
}
function bitcount(n){ let c = 0; while (n){ c += n & 1; n >>= 1; } return c; }
function WF27A(species){
  INIT_ACOMM(species);
  const race = species.species_id;
  V['ALIEN-RACE'] = race;
  if (species.subjects.length){
    // WDA61 foreign-language: ((race&7)>0 AND bitcount==1) OR 6<=race<9
    V.WDA61 = (((race & 7) > 0 && bitcount(race) === 1) || (race >= 6 && race < 9)) ? 1 : 0;
    if (V.WDA61){
      V['A-SYLLABLES'] = species.syllables.slice(0, 0x20);  // MOVE-SYLLABLES
      // A-CAPT / A-SHIP from A-WORD with encounter-seeded args @5077
      V['A-SHIP'] = aWordSeed(FRND(), (RRND(0, 16) | 2));
      V['A-CAPT'] = aWordSeed(FRND(), (RRND(0, 16) | 2));
    } else {
      V['A-SYLLABLES'] = [];
      V['A-CAPT'] = 'COMMANDER';
      V['A-SHIP'] = 'VESSEL';
    }
  } else {
    V.TERMINA = 1;
  }
  const hf = qHOSTILE() || qFIGHT();
  V['?A-WEAP'] = (hf && WDA3B) ? 1 : 0;
  V['?A-SHIELDS-UP'] = ((hf || qNEUTRAL()) && !qALIEN_RACE_6() && WDA37) ? 1 : 0;
}
function aWordSeed(seed, len){
  if (!V['A-SYLLABLES'].length) return 'X';
  const msw = AORIG.originator.max_syllables_per_word || 1;
  const n = len % msw;
  let out = '';
  for (let i = 1; i < n + 2; i++){
    out += V['A-SYLLABLES'][(seed * i) % 0x20] || '';
  }
  return (out || 'X').slice(0, 15);
}

/* ====================================================================
   Ship panel sync -> WD9CA change-flag bits
   ==================================================================== */
let lastShields = null, lastWeapons = null;
function syncShipPanel(){
  const s = document.getElementById('shieldsUp').checked ? 1 : 0;
  const w = document.getElementById('weaponsArmed').checked ? 1 : 0;
  if (lastShields !== null && s !== lastShields) V.shieldFlagBit = 1;
  if (lastWeapons !== null && w !== lastWeapons) V.weaponFlagBit = 1;
  lastShields = s; lastWeapons = w;
  V.shieldsUp = s; V.weaponsArmed = w;
  V.WDA65 = (parseInt(document.getElementById('strAdv').value) || 0);
  V['A-STRENGTH'] = 0;
  V['COMM-OFF-SKILL'] = parseInt(document.getElementById('commSkill').value) || 0;
}

/* ====================================================================
   UI
   ==================================================================== */
const POSTNAME = {1:'OBSEQUIOUS',2:'FRIENDLY',4:'NEUTRAL',8:'HOSTILE',16:'FIGHT'};
function refreshUI(){
  if (!V) return;
  const now = TIME();
  const okIn = Math.max(0, V['OK-TALK'] - now);
  const tiredIn = Math.max(0, V['TIRED-TIME'] - now);
  document.getElementById('stats').innerHTML =
    '<span>EDL <b>' + V.EDL + '</b></span>'
  + '<span>A-POSTU <b>' + (POSTNAME[V['A-POSTU'] & 0xff] || V['A-POSTU']) + '</b></span>'
  + '<span>%TALK <b>' + V['%TALK'] + '</b></span>'
  + '<span>#A-PHR <b>' + V['#A-PHRASES'] + '/' + V['#A-PHRASES-LIMIT'] + '</b></span>'
  + '<span>#A-HAILS <b>' + V['#A-HAILS'] + '</b></span>'
  + '<span>HAILER <b>' + V.HAILER + '</b></span>'
  + '<span>P-POSTURE <b>' + (POSTNAME[V['P-POSTURE']] || '-') + '</b></span>'
  + '<span>P-QUES <b>' + V['P-QUES']
      + (V['P-QUES'] ? ' (answer when OK-TALK=0)' : '') + '</b></span>'
  + '<span>OK-TALK <b>' + (okIn/1000).toFixed(1) + 's</b></span>'
  + '<span>TIRED <b>' + (tiredIn/1000).toFixed(1) + 's</b></span>'
  + '<span>WAIT? <b>' + V['?WAITING-FOR-ANSWER'] + '</b></span>'
  + '<span>TERMINA <b>' + V.TERMINA + '</b></span>'
  + '<span>LOCK-OUT <b>0x' + V['(LOCK-OUT)'].toString(16) + '</b></span>'
  + '<span>#VESS <b>' + V['#VESS'] + '</b></span>'
  + '<span>A-CAPT <b>' + V['A-CAPT'] + '</b></span>'
  + '<span>A-SHIP <b>' + V['A-SHIP'] + '</b></span>';
  renderButtons();
}
let lastBtnSig = '';
function renderButtons(){
  // Only rebuild the row when its state actually changes -- rebuilding on
  // every 250 ms repaint destroys the <button> under the user's cursor
  // and eats the click.
  const sig = BTN + '|' + (V ? V.HAILER : '') + '|' + (RENDERING ? 1 : 0)
            + '|' + (vprobe ? 1 : 0) + '|' + (saYN ? 1 : 0);
  if (sig === lastBtnSig) return;
  lastBtnSig = sig;
  const div = document.getElementById('buttons');
  div.innerHTML = '';
  function mk(label, fn){
    const b = document.createElement('button');
    b.textContent = label;
    b.disabled = RENDERING;
    b.addEventListener('click', fn);
    div.appendChild(b);
  }
  if (!V || V.TERMINA && LOOP === 1 && BTN === 'none') return;
  if (BTN === 'hail'){
    mk(V.HAILER === 2 ? 'RESPOND' : 'HAIL', () => { COMMUNICATE(); refreshUI(); });
    mk('BYE', () => { V['(STOP-COMM)'] = 1; sysLine('[LEAVING ENCOUNTER]'); BTN='none'; refreshUI(); });
  } else if (BTN === 'posture'){
    mk('FRIENDLY',   () => postureCont(0));
    mk('HOSTILE',    () => postureCont(1));
    mk('OBSEQUIOUS', () => postureCont(2));
  } else if (BTN === 'menu'){
    mk('STATEMENT', () => { gtCM(0); refreshUI(); });
    mk('QUESTION',  () => { gtCM(1); refreshUI(); });
    mk('POSTURE',   () => { gtCM(2); refreshUI(); });
    mk('TERMINATE', () => { gtCM(3); refreshUI(); });
  } else if (BTN === 'yn'){
    mk('YES', () => { ynClick(0); });
    mk('NO',  () => { ynClick(1); });
    mk('BREAK-OFF', () => { ynClick(2); });
  } else if (BTN === 'subjects'){
    mk('THEMSELVES',  () => postureCont(0));
    mk('OTHER RACES', () => postureCont(1));
    mk('OLD EMPIRE',  () => postureCont(2));
    mk('ANCIENTS',    () => postureCont(3));
    mk("GEN'L INFO",  () => postureCont(4));
    const note = document.createElement('span');
    note.style.color = 'var(--muted)';
    note.style.fontSize = '11px';
    note.textContent = '(>BUTTON blocks the comm loop until you pick -- COMM-OV @4374)';
    div.appendChild(note);
  }
  if (BTN === 'posture'){
    const note = document.createElement('span');
    note.style.color = 'var(--muted)';
    note.style.fontSize = '11px';
    note.textContent = '(>BUTTON blocks the comm loop until you pick)';
    div.appendChild(note);
  }
}
function ynClick(sel){
  if (vprobe){ if (sel === 2){ TERMINATE(); vprobe = null; } else vprobeAnswer(sel === 0); refreshUI(); return; }
  if (saYN){ if (sel === 2){ TERMINATE(); saYN = null; BTN='menu'; } else saYN(sel === 0); refreshUI(); return; }
  // COMM-LOOP2 Y/N branch @4795-4809
  if (V['?WAITING-FOR-ANSWER']){
    V['?WAITING-FOR-ANSWER'] = 0;
    const adj = qREPEAT() ? 0 : 3;
    CAPT_();
    gtYN(sel + adj);
    V['#A-HAILS'] = 0;
    BTN = 'menu';
  }
  refreshUI();
}

/* ====================================================================
   Encounter setup
   ==================================================================== */
function newEncounter(){
  const seedEl = document.getElementById('rngSeed');
  SEED = (parseInt(seedEl.value) || 1) & 0xFFFF;
  seedEl.value = String(((SEED + 1) & 0xFFFF) || 1);
  V = freshVars();
  renderQ = []; RENDERING = false; saYN = null; vprobe = null;
  lastShields = null; lastWeapons = null;
  ctEl().innerHTML = '';
  PCAPT = DATA.species.find(s => s.species_id === 0x10);
  const sel = document.getElementById('species');
  const species = DATA.species[parseInt(sel.value)];
  // deep-copy so FC bumps / BASE-EDL writes don't leak across encounters
  const sp = JSON.parse(JSON.stringify(species));
  const cap = JSON.parse(JSON.stringify(PCAPT));
  PCAPT = cap;
  V['SPACIAL-CONTEXT'] = parseInt(document.getElementById('ctx').value);
  syncShipPanel();
  INIT_GCOMM();
  WF27A(sp);
  V['?COMM-BTNS'] = 1;        // CL1 @4934
  V['(STOP-COMM)'] = 0;
  buildExperts();             // fresh RULEARR order (promotion is per-encounter)
  LOOP = 1;
  BTN = 'hail';
  SA_PENDING = false;
  sysLine('[ENCOUNTER: ' + sp.species_name + '  RACE=' + sp.species_id
        + '  BASE-EDL=' + sp.originator.initial_edl
        + '  T%=' + sp.originator.talkativeness
        + '  A-POSTU=' + (POSTNAME[V['A-POSTU'] & 0xff]) + ']');
  refreshUI();
}

document.addEventListener('DOMContentLoaded', () => {
  const sel = document.getElementById('species');
  DATA.species.forEach((sp, i) => {
    const o = document.createElement('option');
    o.value = i;
    const n = sp.subjects.reduce((a, s) => a + s.phrases.length, 0);
    o.textContent = sp.species_name + ' (race ' + sp.species_id + ', ' + n + ' phrases)';
    if (n === 0 || sp.species_id === 0x10) o.disabled = true;
    sel.appendChild(o);
  });
  for (let i = 0; i < DATA.species.length; i++){
    const sp = DATA.species[i];
    if (sp.species_id !== 0x10 && sp.subjects.some(s => s.phrases.length)){ sel.value = i; break; }
  }
  function syncCtxChoices(){
    // Populate the encounter-site selector from the game data for the
    // selected race (the ?HOME-PLANET flags of its ENCOUNTER instances).
    const sp = DATA.species[parseInt(sel.value)];
    const sites = ENC_SITES[sp.species_id] || [[1, 'Ship encounter']];
    const ctxSel = document.getElementById('ctx');
    const prev = ctxSel.value;
    ctxSel.innerHTML = '';
    for (const [ctx, label] of sites){
      const o = document.createElement('option');
      o.value = String(ctx);
      o.textContent = label;
      ctxSel.appendChild(o);
    }
    if ([...ctxSel.options].some(o => o.value === prev)) ctxSel.value = prev;
  }
  sel.addEventListener('change', () => { syncCtxChoices(); newEncounter(); });
  syncCtxChoices();
  document.getElementById('ctx').addEventListener('change', newEncounter);
  document.getElementById('reset').addEventListener('click', newEncounter);
  newEncounter();
  setInterval(mainTick, 66);       // ~15 Hz 8086 main loop
  setInterval(refreshUI, 250);     // status repaint
});
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, default=DEFAULT_XML)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    if not args.xml.is_file():
        print(f"missing {args.xml}; run extract_npc_comms.py first", file=sys.stderr)
        return 1

    data = xml_to_data(args.xml)
    json_text = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    html = HTML_TEMPLATE.replace("__DATA__", json_text)
    args.out.write_text(html, encoding="utf-8")

    total = sum(len(s["phrases"]) for sp in data["species"] for s in sp["subjects"])
    syl = sum(1 for sp in data["species"] if sp["syllables"])
    print(f"wrote {args.out} -- {len(data['species'])} species, {total} phrases, "
          f"{syl} syllable tables ({len(json_text):,} chars JSON)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
