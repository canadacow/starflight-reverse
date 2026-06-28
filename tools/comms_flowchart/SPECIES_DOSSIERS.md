# Starflight 1 — Species Communication Dossiers

Compiled from the shipped binary's conversation data: phrase trees with
posture/context gates and EDL deltas (`starflt1_npc_comms.xml`, extracted
from `Starb.com`), the COMM-OV expert rules, and the COMMSPEC-OV
species-action chains.

**How to read the numbers.** Every encounter tracks EDL
(encounter-disposition-level, 0–100, higher = angrier). The race's
A/B/C thresholds slice it into bands: `EDL < A` FRIENDLY, `< B` NEUTRAL,
`< C` HOSTILE, `≥ C` FIGHT (combat, conversation over). The alien only
speaks lines legal for its current band, so the *same question gets
different answers at different EDL*. Your levers: posture choice (applies
the race's OPE/FPE/HPE delta), Y/N answers to their questions
(per-question deltas), statements (posture effect ÷ phrases spoken —
diminishing returns), shields ±5 / weapons ±10, ignoring hails (+4, +9),
stalling on questions (impatience), and firing (+100). Each turn spends a
per-posture phrase budget (OBS 10–20, FRI 10–15, NEU 5–10, HOS 4–7,
FIGHT 0); when it runs dry they sign off.

A note on language: races 1/2/4/6/7/8 (Elowan, Gazurtoid, Ancients,
Spemin, Thrynn, Veloxi) speak through the translator. With a weak
communications officer (COMM-OFF-SKILL), words garble into the race's
syllable table — Veloxi dissolves into "TZIKSIVU," Thrynn into sibilant
hash. Train your comm officer before intelligence-gathering runs.

---

## ELOWAN — race 1

| | |
|---|---|
| Start | EDL 44 → **NEUTRAL** (A=25, B=60, C=60) |
| Reachable | FRIENDLY / NEUTRAL / FIGHT — **no HOSTILE band** (B=C) |
| Posture effects | Friendly **−10**, Hostile **+20**, Obsequious 0 |
| Talkativeness | 25 · Surrender: **never** |
| Voice | Shakespearean thee/thou, verse, gentle |

A plant race of philosophers and theoretical scientists, few in number,
preyed upon by the Thrynn. There is no hostile band: anger them past 60
and they go straight to combat. But the friendly path is short — two
Friendly postures (−20) drops EDL below 25.

**Their questions (the safe play):**

| Question | YES | NO | Play |
|---|---|---|---|
| Art thou friends or allies of the Thrynn? | **+50** | −4 | **NO.** |
| Hast thou or thine ever partaken of headfruit? | **+50** | −2 | **NO.** |
| Art thou and the Institute of Old affiliated? | −10 | 0 | YES |
| Was not Arth a Noah colony? | −3 | 0 | YES |
| Hast thou to the Dead Zone been…? | 0 | 0 | either |

Two +50 landmines, both Thrynn-related. Claiming Thrynn friendship or
headfruit consumption to an Elowan ends the relationship on the spot.

**Special actions at conversation start:**
- If **Elan has been destroyed**: "THOU HAST DONE A DEED MOST UNTHINKABLY
  FOUL…" — EDL locked to 100, permanent war. No recovery, ever.
- If a **Thrynn crew member** is aboard (and they're not already friendly):
  they refuse all dealings.
- If allied with the Thrynn: "THEREFORE ART THOU ENEMIES OF THE ELOWAN."
- If FRIENDLY: they ask "IS THINE NEED FOR ENERGY DIRE?" — answer YES with
  under 200 energy and they gift **15 units of fuel**. Answer YES while
  rich and they catch the lie (+8 EDL).

**Intelligence value — the best free intel in the game:**
- **"THE SUN OF THE PLANET THOU CALL'ST ARTH SHALL FLARE IN THE FINAL WEEK
  OF YOUR TEN-MONTH OF THIS YEAR."** The doomsday clock, stated plainly.
- The Thrynn's sun flares in nine-month — and the Elowan won't warn them.
- Crystal Planet doctrine: it created the coreward **Dead Zone**, orbits
  the intermediate zone, unleashes a mighty force on approach (a certain
  device stays it), and is vulnerable **only at the Nexus of Control**,
  findable only with the lost **Crystal Cone**.
- **Elan is the Elowan nursery world** — island world around the yellow
  sun at **148,63**. Compare with the Thrynn's version below.
- Their birth system: Eleran (Thrynn: "Thoss"), orange star at **129,33**;
  Elowan second planet, Thrynn fourth.
- Four Seedlings constellation: Akteron, Gaal, Iridani, Echt — and the
  children's song marks Akteron as "the brightest seedling… at last it
  too will fall."
- Uhlek: a single mind buried in subterranean caverns; they migrate
  outward every 100-score years. Minstrels are the "Delasa'alia."
  Spemin: "pamper to appease; what is useful, gain only by force."

**Handling.** Go Friendly twice, say NO to anything Thrynn, then drain
their topic pools — they have the largest knowledge base of any organic
race and the gentlest temper. Never carry Thrynn crew to the meeting.

---

## THRYNN — race 7

| | |
|---|---|
| Start | EDL 44 → **NEUTRAL** (A=30, B=60, C=80) |
| Posture effects | Friendly **−8**, Hostile **+20**, Obsequious **+5** (they despise groveling) |
| Talkativeness | 25 · Surrender: yes (in space) |
| Voice | Sssibilant hisssing, lawyerly, treaty citations |

Reptilian "diplomats" — practical, hierarchical, social-Darwinist, and
the game's master manipulators. Note the obsequious *penalty*: cowering
disgusts them ("ANY RRACE WHO DOESS THISS DESERVESS TO DIE").

**Their questions:**

| Question | YES | NO | Play |
|---|---|---|---|
| You do wish to become allies, do you not? | −5 | +10 | YES |
| Are you friends of the Elowan? | **+30** | 0 | **NO** |
| Do you fight the Gazurtoid? | −3 | +5 | YES |
| Willing to destroy Elan, "secret base of the Uhlek"? | −5 | +10 | see below |
| Members of the old Human Empire? | 0 | 0 | either |
| Have you destroyed Elowanian ships? | −5 | +3 | YES pleases them |

**THE ELAN DECEPTION.** The Thrynn's OTHER-RACES pool claims: *"THE UHLEK
ARE THE EVILESST OF ALL RACES. IF ONE WAS TO DESTROY THEIR SECRET PLANET
OF OPERATIONS WITH A BLACK EGG BOMB… THIS PLANET IS CALLED ELAN AND IS THE
2ND PLANET OF THE SYSTEM 148,63."* That is not an Uhlek base. It is the
Elowan nursery world (see Elowan dossier — same coordinates, from the
parents). Saying YES to their Elan question buys 5 EDL of Thrynn goodwill
toward committing genocide; actually doing it makes the Elowan eternal
enemies. The real Uhlek target is elsewhere (see Spemin). They also smear
the Minstrels ("spies — destroy them as we do") and rewrite history
("the Elowan invaded our system… we drove them away").

**Special actions:** Elowan crew aboard → "MOSSST RREGRRETABLE," dealings
off. Plutonium in the hold → they offer **84 energy crystals** for it
(they need it; conveniently, "the Elowan use plutonium in their ships —
salvage their wrecks"). When friendly they peddle a 30-crystal
"invulnerability device" — pure snake oil; refuse with dignity.

**Genuine intelligence (their device-trading obsession pays):**
- **Tesseract** — stolen by the Uhlek, on the 5th planet of **18,50**.
- **Cylindrical Red Device** — on old outpost world Koann-3, system
  **112,200**, at **59N × 64W**.
- **Shimmering Ball** — in a Gazurtoid nebula; reachable via the
  continuum flux at the **Cross Nexus, 98,79**.
- **Ring Device** — somewhere on northern **Mars**, old Earth system
  (creates continuum-flux displays — the Noah missions needed it).
- **Crystal Pearl** — auto warp-out device, "in the City of the Ancients."
- Dodecahedron = an **ancient distress beacon** that lures ships; they'll buy it.
- Orb device translates Spemin speech; built by Thrynn, lost; reward offered.
- A large ancient ruin at **42S × 13W, planet 2 of 154,62** (deep in Elowan space).
- The derelict Empire colony ship is in system **175,94** — "the androids
  wait for a colony group that will never come" (see Mechan).
- Gazurtoid ships shrug off missiles — **use lasers**.

**Handling.** Friendly posture, agree to the alliance, sell them
plutonium, mine the device intel — and believe nothing they say about
other races. Never obsequious, never Elowan-crewed.

---

## VELOXI — race 8

| | |
|---|---|
| Start | EDL 44 → **NEUTRAL** (A=20, B=60, C=80) |
| Posture effects | Friendly 0, Hostile **+20**, Obsequious **−8** (flattery works) |
| Talkativeness | 25 · Surrender: yes |
| Voice | Gloriously mangled English ("US IS SURRENDER MOST PEACEFUL") |

Ancient insect empire, 100,000 years old, six-legged worshippers of the
number 6 and of their 2-kilometer Queen on Votiputox. Arrogant but
genuinely informative — their entire topic tree is legal in *every*
posture, so even an angry Veloxi gossips.

**Their questions:**

| Question | YES | NO | Play |
|---|---|---|---|
| Is the you alien part of Old Empire? | +12 | 0 | NO |
| Coming to worship of Illustrious Queen? | −4 | **+20** | **YES** |
| Is you killing the Spemins? | −4 | 0 | YES amuses them |
| Of course Veloxi are superior. Agreeing? | 0 | +10 | YES |
| Searching for energy crystals of Ancients? | **+15** | 0 | **NO** |

Worship the Queen, agree they're superior, deny prospecting. (They guard
the Ancients' relics jealously — admitting you hunt endurium is a
trespass confession.)

**Special actions:** carrying the **Small Egg** → return it or it's war
(EDL → 100). Carrying the **Focusing Stone** → hand it over (−40 goodwill)
or refuse (+50). At HOSTILE/NEUTRAL with energy aboard they shake you
down for tribute (3 or 9 crystals; refusing +30).

**The Prophecy of the Egg — the endgame, in Veloxi mythology** (FRIENDLY
only; befriend them to hear it):
- "**THE GREAT EGG AT 192,152** IS MADE BY ANCIENTS" — the Crystal
  Planet's location, stated as scripture.
- The Great Egg travels from core outward, **causes the sun of any living
  system to flare**, drives fleeing races before it, and will destroy all
  life in the galaxy…
- …except the Queen — **as long as the Veloxi hold the Small Egg**
  (why they demand it back).
- The Small Egg rests in the great hexagon on sacred **Sphexi — first
  planet at 132,165** (drone-guarded; see VProbe).
- "**OF COURSE ANSWERING VELOXI PROBE IS BY 6 MULTIPLES THE YES ANSWER**"
  — they literally hand you the drone password.

**Other hard intel:** Empire ruins at **34N × 28E** on the ice planet of
the downspin Staff system; forbidden Empire base at **28N × 4E, first
planet of 143,115**; old distress call from **175,94** ("Veloxi could
caring less"); lifeforms and mountain minerals in **149,133**; pirate
**Harrison** stole the Focusing Stone in 3330 (return it: "VELOXI TOO
GRATEFUL"); Phlegmak/Numlox exterminated by 3250, last battle at
**35S × 99E, 2nd planet in the handle of the Axe**; the Queen's hive-mind
once ran through the Focusing Stone.

**Handling.** The comedy option that pays out the main quest. Obsequious
flattery works (−8). Get them FRIENDLY and they recite the entire Crystal
Planet cosmology plus the probe password. On Votiputox orbit, you get
warnings only — leave.

---

## SPEMIN — race 6

| | |
|---|---|
| Start | EDL 10 → **NEUTRAL** (A=0, B=20, C=80) — **no FRIENDLY band** |
| Posture effects | Obsequious **−8**, Friendly 0, Hostile **+30** |
| Talkativeness | 20 · Surrender: **yes, eagerly** |
| Voice | Cowardly bombast; comedy relief with a payload |

Shapeless blobs, children of the Great Blob Goddess Gurtblunk. They can
never be FRIENDLY (A=0) — their disposition runs from bluster (NEUTRAL)
to threats (HOSTILE) to groveling (OBSEQUIOUS). **All of their real
intelligence is in the OBSEQUIOUS pools** — they only talk when
terrified. Out-power them (the engine compares fleet strength when
deriving posture) or batter their EDL up and let their surrender flag do
the rest; once they've surrendered, they spill.

**Their questions:**

| Question | YES | NO | Play |
|---|---|---|---|
| I suppose you have heard of me before? | −5 | +10 | YES (flatter) |
| Drop shields and disarm — will you do this? | 0 | +10 | YES (then actually do it) |
| Have you battled Spemin ships before? | **+40** | 0 | **NO** |
| You wish to beg us not to harm you? (hostile) | −10 | +5 | YES |
| Envious of us, come to learn? (hostile) | 0 | +5 | YES |
| Spies and assassins? Pillage and kill? | **+50** | 0 | **NO** |
| You wouldn't really harm us, true? (obsequious) | −20 | +3 | YES |

**What the terrified Spemin reveal (all OBSEQUIOUS-gated):**
- **The Uhlek mind-ganglion is on the life-bearing planet in 55,32.**
  Destroy that planet and "the Uhlek would be helpless." This is the real
  Uhlek kill-shot (contrast with the Thrynn's Elan lie).
- **Secret jump route into Uhlek territory: 106,139 → 64,186 → 35,186.**
- **Veloxi Focusing Stone on the first planet of 81,98.**
- A **City of the Ancients** sits in a nebula just outward of their home
  planet, innermost planet of the system. ("Of course this is secret, and
  any Spemin would die before he would reveal this.")
- The **Crystal Pearl** auto-warps a critically wounded ship to safety.
- Gazurtoid shrug off missiles — lasers required; the Spemin posed as
  water-breathers by sitting in pools of water during comm sessions.
- Begging for their lives: "OUR HOME PLANET… IS AT **82,148**. DESTROY THE
  OTHER SPEMIN SHIPS BUT SPARE US!"

**Handling.** Never approach the homeworld (instant +100 hail). Don't
bother being nice — be strong. The OPE −8 means your obsequious posture
calms them, but the goal is *their* obsequiousness, which comes from
strength advantage and fear. The galaxy's biggest cowards hold three of
its most valuable coordinates.

---

## MECHAN (Mechan 9) — race 3

| | |
|---|---|
| Start | EDL 48 → **NEUTRAL** (A=10, B=75, C=99) |
| Posture effects | none — postures do nothing; **only answers matter** |
| Talkativeness | 20 — but 70% of volunteered turns are QUESTIONS |
| Fleet | warship/transport/scout power 200 — do not fight them |

Empire androids guarding Heaven (the Noah colony), waiting a millennium
for "Group 9." Their conversation is a **verification catechism**: they
interrogate (uniquely, the engine biases Mechan 70/30 toward questions),
and your answers are checked against their programming. Posture buttons
are wasted breath — OPE/FPE/HPE are all zero.

**The catechism (memorize this):**

| Question | Correct | Wrong costs |
|---|---|---|
| Scanners show Empire technology. Confirm? | **YES** | +10 |
| **Are you Group 9?** | **YES** | **+100 — instant attack** |
| Heaven awaits. Are you prepared? | **YES** | +10 |
| **Do you serve Layton?** | **NO** | **+100 — instant attack** |
| We have waited long for Noah. Continue to do so? | **NO** | +10 |
| Maintain Code Blue? | **NO** | +10 |
| Do you verify Code Red? | **YES** | +10 |
| **Are you an enemy of Noah?** | **NO** | **+100** |
| Ready to take your place in the brave new world? | **YES** | +10 |

Pattern: *you are Group 9, finally arrived; Laytonites are the enemy;
the waiting is over; escalate from standby (Code Blue) to active
(Code Red).* Drop their EDL below 10 and the engine writes
**BASE-EDL := 1 — permanent ally**, every future Mechan encounter opens
friendly ("WELCOME GROUP 9. WE ARE MECHAN 9.").

**Special action:** their scanners check your crew. **No human aboard →
"YOU CANNOT BE GROUP 9" (+30)** and verification becomes nearly
impossible. Crew the meeting with humans.

**The verified-friendly Mechan data banks** (answers require FRIENDLY):
- **Endurium was first discovered in ancient ruins on Sol-4 in 2100** —
  quietly, the deepest lore line in the game.
- Institute: based at **75S × 66E on Akteron 6**; underground Earth
  station at **12N × 104W**; Starflight research station at the **north
  pole of Mars**; Noah 1 failed from a ring-device malfunction.
- Empire ruins at **28N × 4E** in the nearby class-G system (Veloxi
  space, drone-guarded — matches the Veloxi's "forbidden" base).
- Ancient ruins at **36N × 90E on the ice planet in our system**; the
  ancients' ruins cluster in M-type systems.
- History: waves 3000 (Numlox/Phlegmak — black-egg planet bombs) and
  3400 (Uhlek/Gazurtoid); Mardan-2 HQ destroyed by Uhlek in 3440; they
  left Earth in 3479; richest world **New Scotland**, second planet,
  upspin end of the Staff; Velox contact 2300, treaty after skirmishes,
  isolationist since 3330; Thrynn & Elowan found 2770, same K-class
  system "downspin of here."
- **Heaven, the 4th planet, awaits several hundred thousand colonists.**

**Handling.** Bring humans, answer the catechism, become Group 9, then
treat them as a free Empire encyclopedia. One wrong sacred answer (Group
9 / Layton / Noah) at any point = +100 = combat with a fleet rated 200.

---

## GAZURTOID — race 2

| | |
|---|---|
| Start | EDL 26 → **HOSTILE** (A=0, B=0, C=40) — FRIENDLY and NEUTRAL do not exist |
| Posture effects | Obsequious **−20**, Friendly 0, Hostile **+30** |
| Talkativeness | 15 · Surrender: never · Warship power 120 |
| Voice | Scripture. Genocidal scripture. |

Aquatic crusaders exterminating air-breathers in their god's name. There
is no diplomatic outcome: the bands are HOSTILE (0–39) and FIGHT (40+),
and they ask no questions, answer no topics — every line in their tree
is liturgy ("AND WITH LOVE COMMITEST MASS GENOCIDE IN MY NAME"). Their
homeworld hail carries an automatic **+100**: "THOU HAST COME UNTO THE
HOLY LAND… NOW WE SHALL CLEANSE THEE IN A RIGHTEOUS BATH OF HOLY FIRE!"

**Intelligence value:** none from them directly — but about them:
missiles are useless against their shielding (Thrynn, Spemin agree —
**use lasers**); they follow the Uhlek outward, having forgotten why
they migrate (Elowan); they tolerate the Spemin, who fake being
water-breathers.

**Handling.** The only "lever" is Obsequious (−20/use), which can hold
EDL under 40 long enough to disengage. You are buying seconds, not
friendship. Leave.

---

## MINSTREL (Delasa'alia) — race 11

| | |
|---|---|
| Start | EDL 0 → **FRIENDLY** (A=B=C=99) — effectively unprovokable |
| Talkativeness | 50 · No ship powers at all (they need no vessel) |

Spaceborne singers, "old beyond counting." Your comm officer reports
*"I AM RECEIVING A MESSAGE BUT THERE DOESN'T SEEM TO BE ANY
TRANSMISSION."* They cannot be angered by any means in the data, take no
questions, and several verses end the contact mid-song (the singer
drifts on).

**The songs are the true cosmology, in order:**
1. *"…BEFORE THE MINSTREL SONGS WERE SUNG, WHEN THIS GALAXY WAS NEW,
   THERE CAME FROM FAR THE CRYSTAL FEW… THEY WERE THE FIRST, THE ONLY
   RACE…"* — the Ancients arrived from outside, first race in the galaxy.
2. *"TIME, IT SEEMS, DOESN'T FLOW. FOR SOME IT'S FAST, FOR OTHERS SLOW…"*
   — the Ancients live on another timescale (compare Elowan: lifespans
   in millennia).
3. *"HARDER STILL TO RECOGNIZE THAT WHICH LIES BEFORE ONES EYES… THAT
   WHICH IS ANCIENT MAY BE NEW…"* — **the answer to the game's riddle is
   in your fuel tank.**
4. *"THE VIRUS SPREAD LIKE BURNING FIRE… THE CRYSTAL ONES HAD TO FIGHT
   BY CAUSING SUNS TO IGNITE. SELF-DEFENSE, IT IS THEIR RIGHT…"* — the
   flares are the Ancients **defending themselves** against "the virus"
   — organic life.
5. *"FROM INWARD OUT THE RACES FLEE… EVER IN A WAVE OF WAR, AND ON THE
   CREST THE STRONGEST RIDE."* — the migration waves explained.

**Handling.** Hail, listen, repeat. The entire mystery of the flares,
the waves, and endurium is delivered free, in rhyme, by the only species
with no agenda. Most players shoot past them.

---

## UHLEK — race 9

No phrase tree. Talkativeness 0. The encounter terminates the moment the
comm channel checks for dialogue — "THE ALIENS REFUSE TO RESPOND" — and
their fleets (rated 255) attack. As the Elowan put it: *"THE UHLEK SPEAK
ONLY WITH THEIR WEAPONS."*

Everything actionable about them comes from others: a single
mind-ganglion buried on the life-bearing planet of **55,32** (Spemin);
a secret jump route in at **106,139 → 64,186 → 35,186** (Spemin); they
destroyed Mardan-2 in 3440 (Mechan); they hold the stolen **Tesseract**
on planet 5 of **18,50** (Thrynn). Kill the ganglion, kill the species.

---

## VELOXI GUARD DRONE (VProbe) — race 10

Automated drones (ship powers 255) guarding the approach to sacred
Sphexi. Talkativeness 100: it *will* engage you, and its entire
vocabulary is one word — **"RESPOND"** — broadcast with an EDL-zeroing
side effect that keeps the exchange ice-calm while it runs its gate:

Six numbers, 15 seconds each. **Answer YES if and only if the number is
a multiple of 6.** One mistake: "PERMISSION TO ORBIT DENIED" — and the
drone, rated 255, enforces. The password protocol is public knowledge —
to friends of the Veloxi, who volunteer: "OF COURSE ANSWERING VELOXI
PROBE IS BY 6 MULTIPLES THE YES ANSWER."

---

## INTERSTEL CORPORATE POLICE — race 21

| | |
|---|---|
| Start | EDL 1, bands A=0/B=8/C=12 — a hair-trigger |
| Hostile posture effect | **+100** — any aggression = instant FIGHT |

The copy-protection encounter. One line, repeated: *"PULL OVER! THIS IS
THE INTERSTEL CORPORATE POLICE… YOU ARE IN VIOLATION OF INTERGALACTIC
SOFTWARE THEFT LAW. DO NOT ATTEMPT TO RESIST."* Their chain runs a
security-code check, seizes your Starport assets, disables your engines,
and asks: "DO YOU AGREE TO COME ALONG PEACEFULLY?" YES = **CREW
ARRESTED — GAME OVER**. NO = combat against warships you cannot beat.
The dossier recommendation is to buy the game.

---

## Minor contacts

**NOMAD PROBE (race 5).** Old Empire survey drone, still dutifully
mapping. Hails for permission, then dumps planetary survey records
(coordinates 163,119 / 149,133 / 94,42 / 163,46 / 179,195 / 17,213 with
bio/mineral densities) and closes the channel. Harmless; the Veloxi
find them annoying. Each transmission ends the conversation.

**MYSTERION SIGNAL (race 4).** A strange ship that answers everything
with the same repeating binary: `00001 01111 00000 100001 00011 00001
11100 100001 11000 11110 01111 11111`. It decodes as Morse (0 = dot,
1 = dash): the ten 5-element groups are Morse numerals and the two
6-element groups are Morse hyphens (`-....-`), reading
**415-348-7910** — a 1986 San Francisco Bay Area phone number (415/348
= San Mateo, Electronic Arts' home town). Their talkativeness of 1
makes the hail a 1-in-400 event per check, and their syllable table is
thirty-two entries of "1" and "0" — so whether your comm officer
translates them or garbles them, Mysterion speech renders as binary.
The Veloxi have seen it: *"THIS SHIP ARE ONLY COMMUNICATING OCCASIONALLY
AND THEN NOT UNDERSTANDING THE FUNNY BALLS."* The funny balls are dots
and dashes.

**DISTRESS BEACON (race 19).** A recorded loop from Captain Smelenuf of
the Empire colony ship *LASTHOPE*, dated 3-10-3480: crash-landed on the
first planet of the system, survivors at **22N × 97W**. Cross-reference:
the Thrynn place the colonist derelict in system **175,94** — the colony
group the Mechans' androids have waited a millennium for (Thrynn:
"the ship was destroyed"; the beacon says put down, not destroyed).

---

## Cross-reference: the lie detector

The same facts, told by different mouths:

| Subject | Source A | Source B | Verdict |
|---|---|---|---|
| **Elan, 148,63** | Elowan: "our sacred nursery world" | Thrynn: "secret Uhlek base — destroy it with a black egg" | **Thrynn lie.** Destroying Elan = permanent Elowan war. |
| **Uhlek weak point** | Spemin: ganglion planet in **55,32** | Thrynn: "Elan, 148,63" | Spemin (terrified) tell the truth. |
| **Crystal Planet** | Veloxi: "Great Egg at **192,152**," kills suns, fears the Small Egg | Elowan: vulnerable only at Nexus of Control, need Crystal Cone | Complementary — both true. |
| **The flares** | Minstrels: Ancients' self-defense against "the virus" | Veloxi: Prophecy of the Egg (same events as scripture) | Same story, two liturgies. |
| **Focusing Stone** | Spemin: first planet of **81,98** | Veloxi: stolen by pirate Harrison, 3330; return = gratitude | Find it there, return it to Veloxi. |
| **Minstrels** | Elowan: ancient, wise, harmless | Thrynn: "spies — destroy them" | Thrynn slander. |
| **Empire base, 28N×4E** | Mechan: "in Veloxi space, drone-guarded" | Veloxi: "143,115 first planet — forbidden" | Same place, both true. |

**The optimal intelligence circuit:** befriend the **Mechan** (catechism)
for Empire history and the Sol-4 endurium revelation → befriend the
**Elowan** (Friendly ×2, deny Thrynn ties) for the flare date and Crystal
Planet doctrine → flatter the **Veloxi** (worship the Queen) for the Great
Egg's address and the drone password → trade with the **Thrynn**
(plutonium) for device coordinates, discounting every word about other
races → terrify the **Spemin** for the Uhlek kill-shot and the secret
route → and whenever a Minstrel sings, stop and listen.

---

# Appendix: The Galaxy Beyond the Comm Channel

What the rest of the dumped data says — the star map (`src/emul/starsystem.h`),
the terrain generator (`src/emul/fract.cpp`), and the planet-side MESSAGE
texts in `starflt1-out/data/instance.txt` (the ruins you read with away
teams). The races tell you *stories*; this data is the *ground truth* they
are stories about.

## The doomsday clock is real, per-system, and ticking forward

Every one of the **270 star systems** carries a `FLAREDATE` (a 16-bit
field on the STARSYSTEM instance, +0x0b). The star's `species` byte is
simply the ASCII letter of its stellar class (O/B/A/F/G/K/M; the galaxy
holds 9 O, 22 B, 19 A, 79 F, 53 G, 33 K, 55 M — and **811 planets**
total).

The engine semantics (verified against the FORTH): STARDATE is a day
counter that **starts the game at −256** (initial value in Stara.com)
and increments every 24 game hours. A star is post-flare when
`STARDATE ≥ FLAREDATE` (WEC04, ANALYZE-OV), all signed — so a negative
FLAREDATE does *not* mean "already flared"; it means "flares on game
day FLAREDATE + 256." Science scans print "(POST-FLARE)" from that same
comparison, and show the pink countdown ("UNSTABLE — ESTIMATED TIME TO
FLARE: N ARTH DAYS") only when the flare is 1–398 days out. Winning the
game (`?WIN`) freezes the schedule.

- **At game start exactly 28 systems are post-flare, spanning x =
  204–232.** The Institute ruins report — "THE DEAD ZONE IS COREWARD OF
  THE X-COORDINATE 200" — matches the data to within four map units.
- **corr(x, flaredate) = −0.90.** The schedule is a *wave* sweeping
  from coreward (high x) outward, exactly as every race describes the
  migration waves. And it keeps sweeping while you play: the first
  in-game flare fires on **day 60 of play** (the corner system at 249,0),
  with a new system going roughly every week or two thereafter.
- **Sol (215,86, class G, 8 planets) and Mardan (217,88) are already
  dead** (their dates fall 60 and 68 days before game start). The
  "Pythagoras constellation at 216,87" named in a ruins message is this
  cluster.
- **Heaven's sun (234,20) is alive at game start — and scheduled to
  flare on day 120 of play.** Votiputox's (150,148) follows on day 200
  and Elan's (148,63) on day 208. The wave is not backstory: left
  unchecked, it consumes the Mechan, Veloxi, and Elowan heartlands
  *during* your campaign.
- **Arth (125,100, class G): day 556 of play** — the true endgame
  deadline, with FLAREDATE 300 landing in "the final week of your
  ten-month," exactly as the Elowan warn. **Thoss/Eleran (129,33):
  day 540** — "in nine-month of this year their sun shall flare, nor
  shall we tell them" — sixteen days before Arth's, also as promised.
- **The Crystal Planet's own system (192,152, class O — one planet,
  the Egg itself): day 288 of play**, right in the wavefront's path —
  "here the Crystal Planet orbits, completing its task ere it moves on."
- The Uhlek ganglion system (55,32): day 836 — the last region to burn.

## Earth's obituary, written in ruins

Sol flared in 3480, and the MESSAGE texts on Earth are its black-comedy
epitaph, datelined right up to the end:

- *"LOG - …PEOPLE ARE PANICKING. THE SOLAR FLARES ARE INTENSIFYING. THE
  BEST ESTIMATES GIVE US 3 DAYS AT THE OUTSIDE. LOG ENTRY 2-28-3480 —
  SURFACE TEMP. IS AT 150 DEGREES C., ONLY BEING THIS FAR UNDERGROUND
  HAS KEPT US ALIVE THIS LONG…"*
- *"NEWSPAPER - FEB. 8, 3465 - THE DEATH OF JOHNNY BEAVER MARKED THE
  EXTINCTION OF THE LAST ANIMAL SPECIES OTHER THAN MAN ON EARTH…"*
- *"NEWSPAPER - JAN 28, 3478 - SCIENTISTS EXPECT CANCER CURE BREAKTHROUGH
  ANY DAY…"* (two years before the sun killed everyone)
- A 3404 ad for **retirement craterside homes by the Sea of Tranquility**
  ("SENIOR CITIZENS 200 YRS AND UP ONLY"), a 260% middle-income tax hike,
  the **First Church of the Last Laugh** ("TODAY'S SERMON - SO FAR, SO
  WHAT?"), brain-transplant donor George Schmenge, and an ancient history
  textbook blaming the downfall of civilization on people who "SIT
  COUNTLESS HOURS IN FRONT OF 2 DIMENSIONAL PHOSPHOR SCREENS AND LIVE OUT
  FANTASIES" — the game reviewing its own player.
- *"CORNERSTONE INSCRIPTION - BEN AND ANNA'S ACADEMY OF INDEPENDENT
  THINKING"* and the *"RONALD PETER GAAL MEMORIAL RESEARCH STATION"*
  (GAAL is also one of the Four Seedlings stars) — and see McConnell
  below: the dev team buried itself in the ruins.

## The complete endgame recipe is in one ruin

The PROJECT TELEPORT message chain (3380–3386) is the Institute's own
after-action report, and it hands over the entire win condition:

1. They built **Crystal Base 1** and teleported **Commander McConnell**
   (a Binary Systems developer cameo) one-way to the Crystal Planet's
   surface *with a nuclear explosive*. The detonation was observed
   12h11m later. The planet shrugged it off.
2. The Research Council's conclusion (5-5-3386): destroying the Crystal
   Planet needs exactly three devices: the **Crystal Orb** to nullify the
   defenses — "THIS IS IN THE POSSESSION OF THE VELOX AND IS KNOWN TO
   THEM AS **THE SMALL EGG**"; the **Crystal Cone** to locate the Control
   Nexus from orbit — at **29S × 55W on the first planet of 20,198**,
   deep in Uhlek space (class F, 5 planets, its own flare not due until
   day 720 of play); and a bomb "ON THE ORDER OF BEVA-TONS."
3. The beva-ton bomb exists: *"MICROFILM - …REASON TO BELIEVE THERE IS A
   **BLACK EGG** DEVICE IN SOME PHLEGMAK RUINS AT 52N × 16E ON THE THIRD
   PLANET OF SYSTEM 238,189"* — an A-class system in the Dead Zone,
   matching the Veloxi's war story of exterminating the Phlegmak.

So the path runs: take the Small Egg from the Veloxi (the very artifact
their Prophecy says protects the Queen), run the Spemin's secret route
or fight into Uhlek space for the Cone, rob a dead race's ruins for the
bomb — or be tricked by the Thrynn into dropping it on a nursery instead.

## Harrison the pirate, triangulated

Three independent sources converge on one man:

- Veloxi (comm): pirate **Harrison** stole the Focusing Stone in 3330.
- New Scotland ruins: *"…HAVE FINALLY LOCATED HARRISON'S BASE OF
  OPERATIONS ON NEW SCOTLAND… WE BELIEVE HE MAY HAVE RELOCATED AT
  **44S × 137W ON THE FIRST PLANET OF SYSTEM 81,98**."*
- Spemin (comm, groveling): the Focusing Stone is "on the first planet
  of the system 81,98."

Same planet. Harrison's bolt-hole *is* the Focusing Stone site — plus
his lieutenants' base coordinates ("REPORT IMMEDIATELY TO BASE 59N × 22E
FOR NEW ORDERS FROM HARRISON") for the rest of his loot. The Thrynn's
rod-device lead ("once possessed by a human named Harrison who lived on
New Scotland") is the same trail from a fourth angle.

## Smaller cross-checks that all land

- *Cloaking device*: an Empire intelligence report in the ruins says the
  Gazurtoid stole it and a probe tracked their tachyon trail **to system
  68,66** — a real M-class, 4-planet system in Gazurtoid space.
- The crashed **Noah 9** captain's log (dated Halloween 3480): "OUR SHIP
  WAS SABOTAGED BY THE LAYTONITES… THE MECHANS ARE CURRENTLY IN
  PREPARATION PHASE **CODE BLUE**. OUR ARRIVAL WOULD HAVE INITIATED
  **CODE RED**." — the answer key to two Mechan catechism questions,
  found on a planet, written by the real Group 9.
- A farming colony's supply request names **Colony Control at 16S × 20W,
  planet 4, system 118,146** (F-class, 4 planets) — hyper-triticale and
  an "infestation of small furry creatures."
- One ruin's only legible content: *"PLANETARY COORDINATES 12N × 32E."*

## Every planet fits in two bytes

`fract.cpp` documents the trick that made an 811-planet galaxy fit on
two floppies: a planet's entire terrain derives from a **16-bit seed**.
A 48×24 signed-byte Mercator map is fractally expanded on demand by
recursive midpoint displacement (`FRACTALIZE`), with the displacement
RNG **re-seeded deterministically from the cell coordinates** (the
XYANCHOR path XORs per-row and per-column LCG streams with the global
seed) — so terrain is identical on every visit and at every zoom level
without storing a single height map. Sphere wrapping (`SWRAP`) folds
coordinates over the poles so the fractal tiles a globe. Roughness is
tuned by two constants: MERCATOR scale 117 (continents), CONTOUR scale
20 (landing-site relief), both decaying by ratio 32767/20882 ≈ 1.57 per
recursion level. Colors come from an EGA 16-color table through a
per-planet-archetype palette. In this port, exactly one world opts out
of the fractal: planet instance **0x10ad — Earth** — which loads a
hand-made PNG, making Earth the only artisanal planet in a procedurally
generated galaxy.

