"""Dump every species' complete conversation data (organized by subject,
with all gates) to a text file for dossier writing."""
import xml.etree.ElementTree as ET
from pathlib import Path

SUBJ = {1:'HAILING', 2:'HAILING-RESPONSE', 5:'I-DONT-KNOW',
        6:'WHATS-YOUR-ANSWER', 7:'THEMSELVES', 8:'OTHER-RACES',
        9:'GENL-INFO', 10:'OLD-EMPIRE', 11:'ANCIENT-ONES',
        13:'STATEMENT', 14:'QUESTION', 15:'ENOUGH-TALKING'}
LP = {1:'OBS', 2:'FRI', 4:'NEU', 8:'HOS', 16:'FGT'}

root = ET.parse(r"C:\dev\starflight-reverse\starflt1_npc_comms.xml").getroot()
out = []
for sp in root.findall('species'):
    name = sp.get('species_name')
    o = sp.find('originator_record')
    rec = {c.tag: c.text for c in o} if o is not None else {}
    out.append(f"########## {name} (id {sp.get('species_id')}) ##########")
    out.append("REC " + " ".join(f"{k}={v}" for k, v in rec.items()))
    syl = sp.find('syllables')
    if syl is not None:
        out.append("SYLLABLES: " + " ".join((s.text or '') for s in syl.findall('syl')))
    for sub in sp.findall('subject'):
        code = int(sub.get('code', '0'), 16)
        out.append(f"-- subject {code} {SUBJ.get(code, '?')} --")
        for p in sub.findall('phrase'):
            lp = int(p.find('legal-postures').get('mask'), 16)
            lsc = int(p.find('legal-spatial-contexts').get('mask'), 16)
            ua = p.find('unconditional-action').get('kind')
            uad = p.find('unconditional-action').get('delta_edl') or ''
            dy = p.find('delta-edl-on-yes').text
            dn = p.find('delta-edl-on-no').text
            txt = p.find('text').text or ''
            lps = '+'.join(n for b, n in LP.items() if lp & b)
            gates = f"[{lps}|lsc{lsc}"
            if dy != '0' or dn != '0':
                gates += f"|Y{dy}/N{dn}"
            if ua != 'NO_OP':
                gates += f"|{ua}{uad}"
            gates += "]"
            out.append(f"  {gates} {txt}")
    out.append("")

Path(r"C:\dev\starflight-reverse\tools\comms_flowchart\_dossier_data.txt").write_text(
    "\n".join(out), encoding="utf-8")
print("wrote _dossier_data.txt,", len(out), "lines")
