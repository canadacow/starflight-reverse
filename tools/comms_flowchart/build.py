"""
Build a self-contained HTML visualizer of each race's conversation
structure in the Starflight 1 COMM module.

The conversation is a state machine (the COMM-OV expert rules), so per
race the meaningful structure is:

  1. The shared engine flow (HAIL/RESPOND -> in-comm loop -> terminate)
  2. The EDL axis: AET/BET/CET posture bands, BASE-EDL start point, and
     every delta that moves EDL (posture effects OPE/FPE/HPE, re-hail
     +4/+9, >IMPATIENT, per-question DEDLY/DEDLN, UA deltas)
  3. The interrogation flow: each QUESTION-pool phrase with its YES/NO
     EDL deltas and the posture band you land in (from BASE-EDL)
  4. Subject x posture availability matrix (click a cell to read the
     actual phrases with their gates)
  5. The COMMSPEC special-action chain for the race

Reads starflt1_npc_comms.xml; emits comms_flowchart.html (offline,
no external dependencies).
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_XML = REPO_ROOT / "starflt1_npc_comms.xml"
DEFAULT_OUT = Path(__file__).resolve().parent / "comms_flowchart.html"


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
                rec[c.tag.replace("-", "_")] = parse_int(c.text)
        subjects = []
        for sub in sp.findall("subject"):
            phrases = []
            for phr in sub.findall("phrase"):
                lp = phr.find("legal-postures")
                lsc = phr.find("legal-spatial-contexts")
                ua = phr.find("unconditional-action")
                dedln = phr.find("delta-edl-on-no")
                dedly = phr.find("delta-edl-on-yes")
                txt = phr.find("text")
                phrases.append({
                    "lp": parse_int(lp.get("mask")) if lp is not None else 0,
                    "lsc": parse_int(lsc.get("mask")) if lsc is not None else 0,
                    "ua": parse_int(ua.get("raw_byte")) if ua is not None else 0x81,
                    "dedln": parse_int(dedln.text) if dedln is not None else 0,
                    "dedly": parse_int(dedly.text) if dedly is not None else 0,
                    "text": (txt.text or "") if txt is not None else "",
                })
            subjects.append({
                "code": parse_int(sub.get("code", "0")),
                "phrases": phrases,
            })
        species_list.append({
            "species_id": parse_int(sp.get("species_id", "0")),
            "species_name": sp.get("species_name", "?"),
            "originator": rec,
            "subjects": subjects,
        })
    return {"species": species_list}


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Starflight 1 -- COMM conversation structure</title>
<style>
  :root { --bg:#0b1020; --panel:#121933; --fg:#e6e9f4; --muted:#95a0c8;
          --accent:#5cc8ff; --line:#2a325a;
          --friendly:#4ae0a0; --neutral:#f4d35e; --hostile:#ff9a4d;
          --fight:#ff4d4d; --obseq:#6fb7ff; }
  html,body{background:var(--bg);color:var(--fg);margin:0;
    font:14px/1.45 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
  body{padding:14px;max-width:1100px;margin:0 auto;}
  h1{font-size:17px;margin:0 0 8px;color:var(--accent);}
  h2{font-size:13px;margin:14px 0 6px;color:var(--accent);
     text-transform:uppercase;letter-spacing:.06em;}
  .panel{background:var(--panel);border:1px solid var(--line);
    border-radius:6px;padding:12px;margin-bottom:12px;}
  select{background:#1b234a;color:var(--fg);border:1px solid var(--line);
    border-radius:4px;padding:6px 10px;font:inherit;}
  .muted{color:var(--muted);}
  /* engine flowchart */
  #flow{font-size:12.5px;}
  .node{border:1px solid var(--line);border-radius:6px;padding:6px 12px;
        background:#1b234a;display:inline-block;max-width:640px;}
  .node .who{font-size:10px;letter-spacing:.08em;color:var(--muted);}
  .node.alien{border-color:#f2c97f;} .node.alien .who{color:#f2c97f;}
  .node.player{border-color:#b6f0a3;} .node.player .who{color:#b6f0a3;}
  .node.term{border-color:var(--fight);} .node.term .who{color:var(--fight);}
  .node .sample{display:block;color:var(--muted);font-style:italic;
        font-size:11.5px;white-space:nowrap;overflow:hidden;
        text-overflow:ellipsis;max-width:600px;}
  .node.pool{cursor:help;}
  .node.pool:hover{background:#27336e;}
  .vline{margin-left:34px;border-left:2px solid var(--line);
         padding:3px 0 3px 12px;color:var(--muted);font-size:11px;}
  .loopbox{border:1px dashed #5cc8ff55;border-radius:8px;padding:10px 12px;
           margin:4px 0 4px 20px;}
  .loopbox > .looptitle{color:var(--accent);font-size:11px;
           letter-spacing:.08em;margin-bottom:6px;}
  .branch{display:flex;align-items:flex-start;gap:8px;margin:7px 0;flex-wrap:wrap;}
  .gate{color:var(--accent);font-size:11px;border:1px solid #5cc8ff44;
        border-radius:10px;padding:2px 8px;white-space:nowrap;margin-top:6px;}
  .seq{color:var(--muted);margin-top:8px;}
  /* phrase popover */
  #tip{position:fixed;display:none;z-index:10;background:#0d1430;
       border:1px solid var(--accent);border-radius:6px;padding:8px 10px;
       max-width:480px;max-height:320px;overflow-y:auto;font-size:11.5px;
       box-shadow:0 4px 18px #000a;}
  #tip.pinned{border-color:#b6f0a3;}
  #tip .t{margin:4px 0;border-left:2px solid var(--line);padding-left:7px;}
  #tip .hdr{color:var(--accent);font-size:10.5px;letter-spacing:.06em;
       margin-bottom:4px;}
  #tip .meta{color:var(--muted);font-size:10px;}
  /* EDL bar */
  #edlbar{position:relative;height:64px;margin:26px 6px 8px;}
  .band{position:absolute;top:18px;height:24px;border-radius:3px;opacity:.85;}
  .tickline{position:absolute;top:10px;height:40px;width:2px;background:#fff;}
  .ticklab{position:absolute;top:-6px;font-size:10px;color:var(--muted);
           transform:translateX(-50%);}
  .basemark{position:absolute;top:44px;font-size:11px;transform:translateX(-50%);
            color:#fff;}
  .deltachips{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px;font-size:11px;}
  .chip{border:1px solid var(--line);border-radius:10px;padding:1px 8px;}
  /* question flow */
  .qnode{border:1px solid #f2c97f;border-radius:6px;padding:7px 10px;margin:8px 0;
         background:#181f3d;font-size:12.5px;max-width:760px;}
  .qarrows{display:flex;gap:14px;margin-top:5px;font-size:12px;}
  .yes,.no{padding:1px 8px;border-radius:4px;}
  .toFRIENDLY{background:var(--friendly);color:#06321c;}
  .toNEUTRAL{background:var(--neutral);color:#332b00;}
  .toHOSTILE{background:var(--hostile);color:#3a1c00;}
  .toFIGHT{background:var(--fight);color:#fff;}
  .toOBSEQUIOUS{background:var(--obseq);color:#082040;}
  /* matrix */
  table{border-collapse:collapse;font-size:12px;}
  th,td{border:1px solid var(--line);padding:4px 10px;text-align:center;}
  th{color:var(--muted);font-weight:normal;}
  td.has{cursor:pointer;background:#1b234a;}
  td.has:hover{background:#27336e;}
  td.none{color:#444;}
  #phraselist{margin-top:8px;font-size:12.5px;}
  .ph{border-left:3px solid var(--line);padding:3px 8px;margin:5px 0;}
  .badges{font-size:10.5px;color:var(--muted);}
  .b{border:1px solid var(--line);border-radius:8px;padding:0 6px;margin-right:4px;}
  /* SA */
  .sa{font-size:12.5px;margin:4px 0;padding-left:14px;}
</style>
</head>
<body>
  <h1>STARFLIGHT 1 -- CONVERSATION STRUCTURE BY RACE</h1>
  <div class="panel">
    <label class="muted">Race:</label>
    <select id="race"></select>
    <span class="muted" id="recap"></span>
  </div>

  <div class="panel">
    <h2>Engine flow <span class="muted" style="text-transform:none">(state
      machine is shared; sample lines below come from the selected race --
      hover any box to read its full phrase pool, click to pin)</span></h2>
    <div id="flow"></div>
  </div>
  <div id="tip"></div>

  <div class="panel">
    <h2>EDL axis &amp; posture bands</h2>
    <div id="edlbar"></div>
    <div class="deltachips" id="deltas"></div>
  </div>

  <div class="panel">
    <h2>Interrogation flow (alien QUESTION pool, subject 14)</h2>
    <div class="muted" style="font-size:11.5px">Landing band computed from
      BASE-EDL; actual band depends on accumulated EDL. Questions are picked
      least-used-first among those legal for the alien's current posture.</div>
    <div id="qflow"></div>
  </div>

  <div class="panel">
    <h2>Phrase availability: subject x posture</h2>
    <div class="muted" style="font-size:11.5px">Cell = number of phrases legal
      in that posture (split space|homeworld when the race has a homeworld
      site). Click to read them. On homeworld sites, alien subjects other
      than HAILING and I-DONT-KNOW redirect to I-DONT-KNOW.</div>
    <div id="matrix"></div>
    <div id="phraselist"></div>
  </div>

  <div class="panel">
    <h2>COMMSPEC special actions (run once at conversation start)</h2>
    <div id="salist"></div>
  </div>

<script>
const DATA = __DATA__;

const SUBJ_NAME = {
  1:'HAILING', 2:'HAILING-RESPONSE', 5:'I-DONT-KNOW', 6:'WHATS-YOUR-ANSWER',
  7:'THEMSELVES', 8:'OTHER-RACES', 9:"GEN'L-INFO", 10:'OLD-EMPIRE',
  11:'ANCIENT-ONES', 13:'STATEMENT', 14:'QUESTION', 15:'ENOUGH-TALKING'
};
const SUBJ_ORDER = [1, 2, 14, 6, 7, 8, 9, 10, 11, 13, 5, 15];
const POSTURES = [[1,'OBSEQUIOUS'],[2,'FRIENDLY'],[4,'NEUTRAL'],[8,'HOSTILE']];
const BANDC = {FRIENDLY:'var(--friendly)', NEUTRAL:'var(--neutral)',
               HOSTILE:'var(--hostile)', FIGHT:'var(--fight)'};

// COMMSPEC SA chains (from COMMSPEC-OV.c SA-CASE @1815)
const SA_TEXT = {
  1: ["?ELAN destroyed -> mortal enemies, EDL := 100 (permanent)",
      "Thrynn crew aboard & not friendly -> refuses to deal",
      "Allied with Thrynn & not friendly -> declares you enemies",
      "FRIENDLY -> offers fuel: 'IS THINE NEED FOR ENERGY DIRE?' (lying when energy >= 200 costs +8 EDL)"],
  7: ["Elowan crew aboard & not friendly -> 'MOSSST RREGRRETABLE'",
      "Allied with Elowan & not friendly -> consider you enemy",
      "Plutonium in hold -> offers to buy (84 energy crystals)",
      "FRIENDLY -> sells fake invulnerability device (30 crystals)"],
  8: ["Small Egg in hold -> demands return; refusing -> war (EDL := 100)",
      "Focusing Stone in hold -> demands it; YES -40 EDL, NO +50 EDL",
      "HOSTILE/NEUTRAL & energy >= 40 -> tribute demand (3 or 9 crystals)"],
  3: ["No human crew detected -> 'YOU CANNOT BE GROUP 9' (+30 EDL)",
      "Answering the Group-9 interrogation correctly -> BASE-EDL := 1 (permanent ally)"],
  10: ["Math gate: 6 numbers, answer YES iff multiple of 6; one mistake = PERMISSION DENIED; 15 s per round"],
  21: ["Security code check -> assets seized -> 'COME ALONG PEACEFULLY?' YES = arrest (game over), NO = combat"],
};

/* ---------- phrase popover (hover to peek, click to pin) ---------- */
const tip = () => document.getElementById('tip');
let tipPinned = false;
function tipShow(anchor, title, phrases){
  if (tipPinned) return;
  const t = tip();
  let h = '<div class="hdr">' + title + ' &mdash; ' + phrases.length
        + ' phrase' + (phrases.length === 1 ? '' : 's') + '</div>';
  for (const p of phrases){
    const extra = [];
    if (p.dedly || p.dedln) extra.push('Y ' + (p.dedly>=0?'+':'') + p.dedly
                                     + ' / N ' + (p.dedln>=0?'+':'') + p.dedln);
    const ua = uaLabel(p.ua); if (ua) extra.push(ua);
    if ((p.lsc & 3) !== 3) extra.push((p.lsc & 1) ? 'space-only' : 'homeworld-only');
    h += '<div class="t">' + p.text
       + (extra.length ? ' <span class="meta">[' + extra.join('; ') + ']</span>' : '')
       + '</div>';
  }
  t.innerHTML = h;
  t.style.display = 'block';
  const r = anchor.getBoundingClientRect();
  let x = r.right + 12, y = r.top;
  if (x + 490 > innerWidth) x = Math.max(8, r.left - 492);
  if (y + t.offsetHeight > innerHeight) y = Math.max(8, innerHeight - t.offsetHeight - 8);
  t.style.left = x + 'px'; t.style.top = y + 'px';
}
let tipHideTimer = null;
function tipHideSoon(){
  // Delay so the cursor can cross the gap from anchor to popover; the
  // popover's own mouseenter cancels the hide.
  if (tipPinned) return;
  clearTimeout(tipHideTimer);
  tipHideTimer = setTimeout(() => { if (!tipPinned) tip().style.display = 'none'; }, 350);
}
function tipKeep(){ clearTimeout(tipHideTimer); }
function attachPool(el, title, phrases){
  if (!phrases.length) return;
  el.classList.add('pool');
  el.addEventListener('mouseenter', () => { tipKeep(); tipShow(el, title, phrases); });
  el.addEventListener('mouseleave', tipHideSoon);
  el.addEventListener('click', (e) => {
    e.stopPropagation();
    if (tipPinned){ tipPinned = false; tipShow(el, title, phrases); tip().classList.remove('pinned'); }
    else { tipPinned = false; tipShow(el, title, phrases); tipPinned = true; tip().classList.add('pinned'); }
  });
}
document.addEventListener('DOMContentLoaded', () => {
  const t = tip();
  t.addEventListener('mouseenter', tipKeep);     // hovering the popover keeps it
  t.addEventListener('mouseleave', tipHideSoon);
  t.addEventListener('click', (e) => e.stopPropagation());
});
document.addEventListener('click', () => {
  tipPinned = false; tip().classList.remove('pinned'); tip().style.display = 'none';
});

function band(sp, edl){
  const o = sp.originator;
  const t = (edl >= o.a_edl_threshold ? 1:0) + (edl >= o.b_edl_threshold ? 1:0)
          + (edl >= o.c_edl_threshold ? 1:0);
  return ['FRIENDLY','NEUTRAL','HOSTILE','FIGHT'][t];
}
function subj(sp, code){ return sp.subjects.filter(s => s.code === code); }
function phrasesOf(sp, code){
  return subj(sp, code).flatMap(s => s.phrases);
}
function hasHomeworldSite(id){ return [2,6,7,8,0x0a].includes(id); }

function renderEDL(sp){
  const o = sp.originator;
  const bar = document.getElementById('edlbar');
  bar.innerHTML = '';
  const pts = [0, o.a_edl_threshold, o.b_edl_threshold, o.c_edl_threshold, 100];
  const names = ['FRIENDLY','NEUTRAL','HOSTILE','FIGHT'];
  for (let i = 0; i < 4; i++){
    const x0 = Math.min(pts[i], 100), x1 = Math.min(pts[i+1], 100);
    if (x1 <= x0) continue;
    const d = document.createElement('div');
    d.className = 'band';
    d.style.left = x0 + '%'; d.style.width = (x1 - x0) + '%';
    d.style.background = BANDC[names[i]];
    d.title = names[i] + ': EDL ' + x0 + '-' + x1;
    d.textContent = (x1 - x0) > 12 ? names[i] : '';
    d.style.textAlign = 'center'; d.style.fontSize = '10px';
    d.style.color = '#10131f'; d.style.lineHeight = '24px';
    bar.appendChild(d);
  }
  for (const [v, lab] of [[o.a_edl_threshold,'A='+o.a_edl_threshold],
                          [o.b_edl_threshold,'B='+o.b_edl_threshold],
                          [o.c_edl_threshold,'C='+o.c_edl_threshold]]){
    if (v <= 0 || v >= 100) continue;
    const t = document.createElement('div');
    t.className = 'tickline'; t.style.left = v + '%';
    bar.appendChild(t);
    const l = document.createElement('div');
    l.className = 'ticklab'; l.style.left = v + '%'; l.textContent = lab;
    bar.appendChild(l);
  }
  const m = document.createElement('div');
  m.className = 'basemark'; m.style.left = Math.min(o.initial_edl,100) + '%';
  m.textContent = '^ BASE-EDL ' + o.initial_edl + ' (' + band(sp, o.initial_edl) + ')';
  bar.appendChild(m);

  const chips = document.getElementById('deltas');
  chips.innerHTML = '';
  const items = [
    ['Player posture FRIENDLY', o.friendly_posture_effect],
    ['Player posture HOSTILE', o.hostile_posture_effect],
    ['Player posture OBSEQUIOUS', o.obsequious_posture_effect],
    ['Shields up / down', '+5 / -5'],
    ['Weapons armed / disarmed', '+10 / -10'],
    ['Ignore 2nd / 3rd hail', '+4 / +9'],
    ['Stall on a question (impatient)', '+2x posture bits'],
    ['Fire weapons', '+100'],
  ];
  for (const [k, v] of items){
    const c = document.createElement('span');
    c.className = 'chip';
    c.textContent = k + ': ' + (typeof v === 'number' ? (v >= 0 ? '+' + v : v) : v);
    chips.appendChild(c);
  }
  document.getElementById('recap').textContent =
    '  T%=' + o.talkativeness + '  surrender=' + (o.surrender ? 'yes' : 'no')
    + '  syllables/word=' + o.max_syllables_per_word;
}

function uaLabel(ua){
  let v = ua & 0xFF; if (v & 0x80) v -= 0x100;
  if (v === 0x7F) return 'UA: TERMINATE';
  if (v === -127) return null;
  return 'UA: EDL ' + (v >= 0 ? '+' + v : v);
}

function renderQFlow(sp){
  const el = document.getElementById('qflow');
  el.innerHTML = '';
  const qs = phrasesOf(sp, 14);
  if (!qs.length){
    el.innerHTML = '<div class="muted">This race never volunteers questions.</div>';
    return;
  }
  const base = sp.originator.initial_edl;
  for (const q of qs){
    const node = document.createElement('div');
    node.className = 'qnode';
    const lpNames = POSTURES.filter(([b]) => q.lp & b).map(([,n]) => n[0]+n.slice(1,3).toLowerCase());
    let html = '<div>' + q.text + '</div>';
    html += '<div class="badges">asked while: ' + lpNames.join('/') + '</div>';
    html += '<div class="qarrows">';
    for (const [lab, d] of [['YES', q.dedly], ['NO', q.dedln]]){
      const landed = band(sp, Math.max(0, Math.min(100, base + d)));
      html += '<span class="' + (lab==='YES'?'yes':'no') + ' to' + landed + '">'
            + lab + ': ' + (d >= 0 ? '+' + d : d) + ' &rarr; ' + landed + '</span>';
    }
    const ua = uaLabel(q.ua);
    if (ua) html += '<span class="chip">' + ua + '</span>';
    html += '</div>';
    node.innerHTML = html;
    el.appendChild(node);
  }
}

function renderMatrix(sp){
  const el = document.getElementById('matrix');
  const pl = document.getElementById('phraselist');
  pl.innerHTML = '';
  const dual = hasHomeworldSite(sp.species_id);
  let html = '<table><tr><th>subject</th>';
  for (const [,n] of POSTURES) html += '<th>' + n + '</th>';
  html += '</tr>';
  for (const code of SUBJ_ORDER){
    const ps = phrasesOf(sp, code);
    if (!ps.length) continue;
    html += '<tr><td style="text-align:left">' + (SUBJ_NAME[code]||code) + '</td>';
    for (const [bit] of POSTURES){
      const inSpace = ps.filter(p => (p.lp & bit) && (p.lsc & 1)).length;
      const inHome  = ps.filter(p => (p.lp & bit) && (p.lsc & 2)).length;
      const label = dual ? (inSpace + '│' + inHome) : String(inSpace);
      const any = inSpace + (dual ? inHome : 0);
      html += '<td class="' + (any ? 'has' : 'none') + '" data-code="' + code
            + '" data-bit="' + bit + '">' + (any ? label : '·') + '</td>';
    }
    html += '</tr>';
  }
  html += '</table>';
  el.innerHTML = html;
  el.querySelectorAll('td.has').forEach(td => {
    const code = parseInt(td.dataset.code), bit = parseInt(td.dataset.bit);
    const ps = phrasesOf(sp, code).filter(p => p.lp & bit);
    attachPool(td, (SUBJ_NAME[code]||code) + ' / '
               + POSTURES.find(([b]) => b === bit)[1], ps);
  });
}

function renderFlow(sp){
  const cap = DATA.species.find(s => s.species_id === 0x10);
  const el = document.getElementById('flow');
  el.innerHTML = '';
  const primaryCtx = (sp.species_id === 0x0a) ? 2 : 1;
  const startBand = band(sp, sp.originator.initial_edl);
  const startBit = {FRIENDLY:2, NEUTRAL:4, HOSTILE:8, FIGHT:16}[startBand];

  function sample(pool){
    // prefer a phrase legal at the race's starting posture + primary site
    const legal = pool.filter(p => (p.lp & startBit) && (p.lsc & primaryCtx));
    const p = legal[0] || pool[0];
    return p ? p.text : '';
  }
  function node(cls, who, label, pool, poolTitle){
    const d = document.createElement('div');
    d.className = 'node ' + cls;
    d.innerHTML = '<span class="who">' + who + '</span> ' + label
      + (pool && pool.length
         ? '<span class="sample">&ldquo;' + sample(pool) + '&rdquo;</span>' : '');
    if (pool && pool.length) attachPool(d, poolTitle, pool);
    return d;
  }
  function vline(text){
    const d = document.createElement('div');
    d.className = 'vline';
    d.innerHTML = text;
    return d;
  }

  const pool = (code) => phrasesOf(sp, code);
  const cpool = (code) => cap ? phrasesOf(cap, code) : [];

  el.appendChild(node('alien', 'ALIEN', 'HAIL', pool(1), sp.species_name + ' HAILING'));
  el.appendChild(vline('&darr; gate: rnd(100) &lt; %TALK <b>and</b> rnd(4)=0 &mdash; '
    + 'ignored? re-hails at 20 s (+4 EDL), again (+9), then gives up'));
  el.appendChild(node('player', 'PLAYER', 'pick posture, RESPOND',
    cpool(2), 'Captain HAILING-RESPONSE (posture-keyed)'));
  el.appendChild(vline('&darr; conversation opens &mdash; COMMSPEC special '
    + 'actions for this race run once (see bottom panel)'));
  el.appendChild(node('alien', 'ALIEN', 'acknowledge', pool(2),
    sp.species_name + ' HAILING-RESPONSE'));

  const loop = document.createElement('div');
  loop.className = 'loopbox';
  loop.innerHTML = '<div class="looptitle">IN-COMM LOOP &mdash; one alien '
    + 'action per ~read-time of the previous line (OK-TALK = chars &times; 55 ms)</div>';

  function branch(gateText, ...nodes){
    const b = document.createElement('div');
    b.className = 'branch';
    const g = document.createElement('span');
    g.className = 'gate'; g.innerHTML = gateText;
    b.appendChild(g);
    for (const n of nodes) b.appendChild(n);
    return b;
  }

  // ANSWER branch -- pool is the union of the topic subjects
  const topicPool = [7, 8, 9, 10, 11].flatMap(c => phrasesOf(sp, c));
  loop.appendChild(branch('player asked a topic &rarr;',
    node('player', 'PLAYER', 'QUESTION (topic + posture phrasing)',
         cpool(14), 'Captain QUESTION templates'),
    node('alien', 'ALIEN', 'ANSWER from topic pool', topicPool,
         sp.species_name + ' topic answers (THEMSELVES / OTHER RACES / GEN\'L / OLD EMPIRE / ANCIENTS)')));
  loop.appendChild(branch('&hellip;topic unknown, locked out, or wrong posture &rarr;',
    node('alien', 'ALIEN', 'I-DON\'T-KNOW', pool(5),
         sp.species_name + ' I-DON\'T-KNOW')));
  loop.appendChild(branch('player makes a statement &rarr;',
    node('player', 'PLAYER', 'STATEMENT (posture-keyed)', cpool(13),
         'Captain STATEMENTS'),
    vlineInline('EDL += posture-effect &divide; #P-PHRASES')));
  loop.appendChild(branch('idle &amp; dice ('
      + (sp.species_id === 3 ? '70%' : '30%') + ' question) &rarr;',
    node('alien', 'ALIEN', 'volunteer STATEMENT', pool(13),
         sp.species_name + ' STATEMENTS'),
    node('alien', 'ALIEN', 'volunteer QUESTION &rarr; Y/N', pool(14),
         sp.species_name + ' QUESTIONS')));
  loop.appendChild(branch('player stalls a question 20 s (&times;3) &rarr;',
    node('alien', 'ALIEN', 're-prompt', pool(6),
         sp.species_name + ' WHATS-YOUR-ANSWER'),
    vlineInline('then impatience: EDL += 2 &times; posture bits')));
  el.appendChild(loop);

  el.appendChild(vline('&darr; phrase budget spent (per-posture limit) or %TALK = 0'));
  const last = document.createElement('div');
  last.style.display = 'flex'; last.style.gap = '10px'; last.style.alignItems = 'center';
  last.appendChild(node('alien', 'ALIEN', 'sign-off', pool(15),
    sp.species_name + ' ENOUGH-TALKING'));
  last.appendChild(node('term', 'END', 'TERMINATE', [], ''));
  el.appendChild(last);

  function vlineInline(text){
    const s = document.createElement('span');
    s.className = 'gate'; s.style.borderStyle = 'dotted';
    s.innerHTML = text;
    return s;
  }
}

function renderSA(sp){
  const el = document.getElementById('salist');
  const items = SA_TEXT[sp.species_id];
  el.innerHTML = items
    ? items.map(t => '<div class="sa">&bull; ' + t + '</div>').join('')
    : '<div class="muted">No special actions for this race.</div>';
}

function render(){
  const sp = DATA.species[parseInt(document.getElementById('race').value)];
  tipPinned = false; tip().style.display = 'none';
  renderFlow(sp);
  renderEDL(sp);
  renderQFlow(sp);
  renderMatrix(sp);
  renderSA(sp);
}

document.addEventListener('DOMContentLoaded', () => {
  const sel = document.getElementById('race');
  DATA.species.forEach((sp, i) => {
    const n = sp.subjects.reduce((a, s) => a + s.phrases.length, 0);
    if (!n || sp.species_id === 0x10) return;
    const o = document.createElement('option');
    o.value = i;
    o.textContent = sp.species_name + ' (' + n + ' phrases)';
    sel.appendChild(o);
  });
  sel.addEventListener('change', render);
  render();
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
    print(f"wrote {args.out} ({len(html):,} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
