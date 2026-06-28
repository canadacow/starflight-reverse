// Headless driver for comms_simulator.html: stub the DOM, fast-forward
// time, simulate a Mechan encounter, and log every comm action.
const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(path.join(__dirname, 'comms_simulator.html'), 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];

// ---- fake time ----
let NOW = 1000000;
global.Date = { now: () => NOW };

// ---- fake DOM ----
const els = {};
function el(id, props){ els[id] = Object.assign({
  value:'1', checked:false, innerHTML:'', textContent:'',
  style:{}, children:[],
  appendChild(c){ this.children.push(c); },
  addEventListener(){}, removeEventListener(){},
  scrollTop:0, scrollHeight:0,
}, props || {}); return els[id]; }
el('species', {value:'0'});
el('ctx', {value:'1'});
el('reset'); el('rngSeed', {value:'7'}); el('commSkill', {value:'250'});
el('shieldsUp'); el('weaponsArmed');
el('crewHuman', {checked:true}); el('crewThrynn'); el('crewElowan');
el('hasStone'); el('hasEgg'); el('hasPlutonium');
el('elanIntact', {checked:true}); el('energy', {value:'100'});
el('strAdv', {value:'0'}); el('stats'); el('ct'); el('pagewait'); el('buttons');

const log = [];
global.document = {
  getElementById: (id) => els[id] || el(id),
  createElement: () => ({ style:{}, set textContent(t){ if (t && t.trim()) log.push(['CT', t]); }, get textContent(){ return ''; },
                          appendChild(){}, addEventListener(){}, className:'' }),
  addEventListener(){}, removeEventListener(){},
};
const timers = [];
global.setTimeout = (fn, ms) => { timers.push({fn, at: NOW + (ms||0)}); return timers.length; };
global.setInterval = () => 0;
global.clearTimeout = () => {};

// run pending timers up to NOW
function pump(){
  let ran = true;
  while (ran){
    ran = false;
    for (let i = 0; i < timers.length; i++){
      if (timers[i] && timers[i].at <= NOW){
        const t = timers[i]; timers[i] = null; t.fn(); ran = true;
      }
    }
  }
}

// strip the DOMContentLoaded block; hoist top-level const/let to var so an
// indirect eval attaches everything to globalThis
let body = script.replace(/document\.addEventListener\('DOMContentLoaded'[\s\S]*?\n\}\);/, '');
body = body.replace(/^const /gm, 'var ').replace(/^let /gm, 'var ');
(0, eval)(body);

// ---- instrument actions ----
const origs = { HAIL_, RESPOND_, ANSWER_, STATEMENT_, QUESTION_,
                TIRED_OF_WAITING_, TIRED_OF_TALKING_, TERMINATE };
HAIL_ = function(){ log.push(['ACTION','HAIL']); origs.HAIL_(); };
RESPOND_ = function(){ log.push(['ACTION','RESPOND']); origs.RESPOND_(); };
ANSWER_ = function(){ log.push(['ACTION','ANSWER subj=' + V['P-QUES']]); origs.ANSWER_(); };
STATEMENT_ = function(){ log.push(['ACTION','STATEMENT']); origs.STATEMENT_(); };
QUESTION_ = function(){ log.push(['ACTION','QUESTION']); origs.QUESTION_(); };
TIRED_OF_WAITING_ = function(){ log.push(['ACTION','TIRED-OF-WAITING']); origs.TIRED_OF_WAITING_(); };
TIRED_OF_TALKING_ = function(){ log.push(['ACTION','TIRED-OF-TALKING']); origs.TIRED_OF_TALKING_(); };
TERMINATE = function(){ log.push(['ACTION','TERMINATE']); origs.TERMINATE(); };
// rebuild expert tables so they bind the instrumented actions
const _bx = buildExperts;

// ---- find Mechan, start encounter ----
const mIdx = DATA.species.findIndex(s => s.species_name === 'MECHAN');
els['species'].value = String(mIdx);
newEncounter();
buildExperts();

function tickFor(ms, label){
  const end = NOW + ms;
  while (NOW < end){
    NOW += 66;
    pump();                 // render queue timers
    mainTick();
  }
}

console.log('=== phase 1: wait for alien HAIL ===');
tickFor(30000);
console.log('HAILER=' + V.HAILER, 'BTN=' + BTN, 'A-POSTU=' + V['A-POSTU']);

console.log('=== phase 2: player RESPONDs (posture FRIENDLY) ===');
COMMUNICATE();           // gtRESPOND -> posture modal
pump();
postureCont(0);          // FRIENDLY
pump();
console.log('#P-PHRASES=' + V['#P-PHRASES'], 'LOOP=' + LOOP);

console.log('=== phase 3: 120 s of conversation; auto-answer YES to questions ===');
let answered = 0;
const endAt = NOW + 120000;
while (NOW < endAt && !V.TERMINA){
  NOW += 66;
  pump();
  mainTick();
  if (V['?WAITING-FOR-ANSWER'] && !RENDERING){
    // let it sit ~2 s then answer YES
    NOW += 2000; pump();
    ynClick(0);
    answered++;
    pump();
  }
}

console.log('\n=== ACTION LOG ===');
for (const [k, v] of log) if (k === 'ACTION') console.log('  ' + v);
const counts = {};
for (const [k, v] of log) if (k === 'ACTION') counts[v.split(' ')[0]] = (counts[v.split(' ')[0]]||0)+1;
console.log('\ncounts:', counts);
console.log('answered Y/N:', answered, ' EDL=' + V.EDL, ' TERMINA=' + V.TERMINA,
            ' #A-PHR=' + V['#A-PHRASES'] + '/' + V['#A-PHRASES-LIMIT']);

/* ============ phase 4: friendly Mechan, player asks OTHER RACES ===== */
console.log('\n=== phase 4: fresh encounter, befriend, ask OTHER RACES ===');
els['rngSeed'].value = '42';
newEncounter(); buildExperts();
log.length = 0;
// wait for hail
let guard = 0;
while (V.HAILER !== 2 && guard++ < 2000){ NOW += 66; pump(); mainTick(); }
COMMUNICATE(); pump(); postureCont(0); pump();   // RESPOND, FRIENDLY
// drive conversation; answer to befriend: YES to GROUP9-ish, NO to LAYTON-ish
guard = 0;
while (V.EDL > 1 && !V.TERMINA && guard++ < 4000){
  NOW += 66; pump(); mainTick();
  if (V['?WAITING-FOR-ANSWER'] && !RENDERING){
    NOW += 1000; pump();
    const qt = (V['A-QUES'] && V['A-QUES'].text) || '';
    const yes = !(qt.includes('LAYTON') || qt.includes('ENEMY OF NOAH'));
    log.push(['ACTION', 'PLAYER-' + (yes ? 'YES' : 'NO') + ': ' + qt.slice(0, 40)]);
    ynClick(yes ? 0 : 1); pump();
  }
}
console.log('befriended: EDL=' + V.EDL + ' A-POSTU=' + V['A-POSTU']
          + ' TERMINA=' + V.TERMINA + ' #A-PHR=' + V['#A-PHRASES'] + '/' + V['#A-PHRASES-LIMIT']);

if (!V.TERMINA){
  // player asks OTHER RACES
  gtCM(1); pump();          // >QUESTION -> subjects modal
  postureCont(1); pump();   // OTHER RACES
  console.log('asked: P-QUES=' + V['P-QUES'] + ' BTN=' + BTN + ' LOOP=' + LOOP);
  // instrument PHRASE_SEARCH result
  const origPS = PHRASE_SEARCH;
  PHRASE_SEARCH = function(){ origPS();
    log.push(['ACTION', 'SEARCH: SUBJECT=' + V.SUBJECT + ' POSTURE=' + V.POSTURE
            + ' found=' + (V['(PHRASE)'] ? ('"' + V['(PHRASE)'].text.slice(0,40) + '"') : 'NULL')]); };
  buildExperts();
  guard = 0;
  while (V['P-QUES'] !== 0 && guard++ < 600){ NOW += 66; pump(); mainTick(); }
  console.log('after 40s: P-QUES=' + V['P-QUES'] + ' #A-PHR=' + V['#A-PHRASES']
            + ' BTN=' + BTN + ' TERMINA=' + V.TERMINA);
  for (const [k, v] of log) if (k === 'ACTION' && (v.startsWith('SEARCH') || v.startsWith('ANSWER') || v.startsWith('PLAYER')))
    console.log('  ' + v);
}

/* ============ phase 5: HOMEWORLD -- the reported stuck loop ============ */
console.log('\n=== phase 5: Mechan HOMEWORLD, respond, run 5 simulated minutes ===');
els['ctx'].value = '2';
els['rngSeed'].value = '99';
newEncounter(); buildExperts();
log.length = 0;
guard = 0;
while (V.HAILER !== 2 && guard++ < 4000){ NOW += 66; pump(); mainTick(); }
console.log('hailed after guard=' + guard + ' HAILER=' + V.HAILER);
COMMUNICATE(); pump(); if (BTN === 'posture') postureCont(0); pump();
const t0 = NOW;
guard = 0;
let entered = false;
while (guard++ < 5000){
  NOW += 66; pump(); mainTick();
  if (LOOP === 2) entered = true;
  if (entered && LOOP === 1) break;          // exitLoop2 happened
  if (V['?WAITING-FOR-ANSWER'] && !RENDERING){ NOW += 1500; pump(); ynClick(0); pump(); }
}
console.log('elapsed=' + ((NOW - t0)/1000).toFixed(1) + 's  TERMINA=' + V.TERMINA
          + '  LOOP=' + LOOP + '  #A-PHR=' + V['#A-PHRASES'] + '/' + V['#A-PHRASES-LIMIT']
          + '  %TALK=' + V['%TALK'] + '  guard=' + guard);
const c5 = {};
for (const [k, v] of log) if (k === 'ACTION') c5[v.split(' ')[0]] = (c5[v.split(' ')[0]]||0)+1;
console.log('phase-5 action counts:', c5);
