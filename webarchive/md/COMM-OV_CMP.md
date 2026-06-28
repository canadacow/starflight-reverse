5 ( ---------------Communications Overlay Prefix----- )
6
7 ( Huffman Decode Vectors )
8 ( Communications Expert: Variables )
9 ( Communications Expert: Variables )
10 ( Communications Expert: Variables )
11 ( Communications Expert: Constants )
12 ( Communications Expert: Fields )
13 ( Communications Expert: Support )
14 ( Communications Expert: Support )
15 ( Communications Expert: Support )
16 ( Communications Expert: Support )
17 ( Communications Expert: Support )
18 ( Communications: phrase search words )
19 ( Communications: phrase search words )
20 ( Communications: Buttons & Player actions )
21 ( Communications Alien comm scrambler )
22 ( Communications Alien comm scrambler )
23 ( Communications Alien comm scrambler )
24 ( Communications Alien comm scrambler )
25 ( Communications phrase connected actions )
26 ( Communications Output mechanics )
27 ( Communications Output mechanics )
28 ( Communications Output mechanics )
29 ( Communications Output mechanics )
30 ( Communications Output mechanics )
31 ( Communications Output mechanics )
32 ( Communications Output mechanics )
33 ( Communications Output mechanics )
34 ( Communications Output mechanics )
35 ( Communications expert: actions EDL )
36 ( Communications expert: actions EDL )
37 ( Communications expert: actions TALKATIVENESS )
38 ( Communications expert: actions AUXILIARY )
39 ( Communications expert: actions AUXILIARY )
40 ( Communications expert: actions COMMUNICATIONS )
41 ( Communications expert: actions COMMUNICATIONS )
42 ( Communications expert: actions COMMUNICATIONS )
43 ( Communications expert: conditions )
44 ( Communications expert: conditions )
45 ( Communications expert: conditions )
46 ( Communications expert: conditions )
47 ( Communications expert: conditions )
48 ( Communications expert: conditions )
49 ( Communications expert: rules EDL )
50 ( Communications expert: rules TALKATIVENESS )
51 ( Communications expert: rules TALKATIVENESS )
52 ( Communications expert: rules TALKATIVENESS )
53 ( Communications expert: rules AUXILIARY )
54 ( Communications expert: rules AUXILIARY )
55 ( Communications expert: rules COMMUNICATIONS )
55 ( Communications expert: rules COMMUNICATIONS )
56 ( Communications expert: rules COMMUNICATIONS )
57 ( Communications expert: rules COMMUNICATIONS )
58 ( Communications: Buttons & Player actions )
59 ( Communications: Buttons & Player actions )
60 ( Communications: Buttons & Player actions )
61 ( Communications: Buttons & Player actions )
62 ( Communications: Buttons & Player actions )
63 ( Communications: Buttons & Player actions )
64 ( Communications: Buttons & Player actions )
65 ( Communications: Buttons & Player actions )
66 ( Communications: Buttons & Player actions )
67 ( Communications: Buttons & Player actions )
68 ( Communications: Buttons & Player actions )
69 ( Communications: Buttons & Player actions )
70 ( Communications: Initialization routines )
71 ( Communications: Initialization routines )
72 ( Communications: Initialization routines )
73 ( Communications: Initialization routines )
74
75 ( ---------------Communications Overlay Suffix----- )
76 ( Suffix Continued )
77
78
79
80
( ---------------Communications Overlay Prefix------------------)

V= 'ICOMM

VOCABULARY COMM-VOC IMMEDIATE

93 OPEN-OVERLAY
COMM-VOC DEFINITIONS

3900 TRANS-ALLOT

MEWT-DP
(Communications Expert: Variables AWK 2/21/85)
V: SUBJECT \ subject used for finding phrase
V: #A-HAILS \ # alien's attempts at hailing
V: #A-PHRASES-LIMIT \ # phrases alien may say before tired of talking
V: LEAST-USED \ use count of least-used phrase in subj.
2V: TIRED-TIME \ clock time after which alien is tired of waiting
2V: OK-TALK-TIME \ clock time after which alien may talk; time enough for player to read phrase
0 C: ?FIRED-WEAPONS \ did the player fire his weapons
\ V: TERMINATED \ terminated communications flag
0 C: ?WAITING-FOR-ANSWER \ T= alien is waiting for answer
V: SPACIAL-CONTEXT \ 1= space 2= homeworld
0 C: ?A-TALKING \ T= alien is current talker

(Huffman Decode Vectors)
AWK 10/31/85) (Communications Expert: Variables AWK 2/21/85)
0 C: ?FOREIGN-LANGUAGE \ T= has alien syllabary
0 C: ?A-SHIELDS-UP \ T=up F=down
0 C: ?A-WEAPONS-ARMED \ T=armed F=not armed
V: P-STRENGTH \ player ship strength
V: A-STRENGTH \ alien ship strength (cumulative)
V: ITALK \ talkativeness of aliens
0 C: ?HAS-SURRENDERED \ T= alien has surrendered
V: ALIEN-RACE \ originator id#
0 C: ?CALLED \ T= alien called for reinforcements
0 C: ?SCANNED \ T= alien scanned player's ship
V: #A-SHIPS \ number of alien ships in this encounter
V: A-CAPT 14 ALLOT \ alien captain's name
V: A-SHIP 14 ALLOT \ alien's ship name
V: P-CAPT 14 ALLOT \ player's captain's name
V: P-SHIP 14 ALLOT \ player's ship name

(Communications Expert: Variables AWK 6/25/85)
1 2V: (ORIGINATOR) \ iaddr of originator when finding phrase
2 2V: (PHRASE) \ iaddr of last phrcontri record output
3 V: HAULER \ who hailed = player 2= alien 0= no one
4 0 C: ?P-RESPOND \ did the player respond
5 V: P-POSTURE \ player's current posture
6 V: P-POSTURES \ bit field of all P-POSTURES this encnt
7 V: P-SUBJECT \ player's current subject
8 V: P-QUES \ player's current subject
9 V: #P-PHRASES \ # player's phrases not incl. hail
10 V: A-POSTURE \ alien's posture
11 V: A-SUBJECT \ alien's current subject
12 V: #A-PHRASES \ # alien's phrases not incl. hail
13 V: POSTURE \ posture used for finding phrase
14 V: LAST-LEN \ length of last phrase sent or rec'd

(Communications Expert: Constants AWK 2/21/85)
2V: A-QUES \ iaddr of alien's question (if asked)
V: CTCOLOR \ color of text printed during comm.
V: COMM-OFF-SKILL \ communications officer's comm skill
V: COMM-RACE \ communications officer's race
0 C: ?NEW-QUESTION \ locked out subject bit field
V: (LOCK-OUT) \ has HUMAN/ELDOWAN/THRYNN/VELOX in crew
V: CTINT \ # of text lines in console text window
1 C: OBSEQUIOUS 2 C: FRIENDLY 4 C: NEUTRAL 8 C: HOSTILE
16 C: FIGHT
1 C: ELDOWAN 2 C: GAZURTOID 3 C: MECHAN 6 C: SPEMIN
7 C: THRYNN 8 C: VELOX 9 C: UHLEK
7 C: THEMSELVES 8 C: OTHER-RACES 9 C: GEN'L-INFO
11 C: ANCIENTS 10 C: OLD-EMPIRE
0 (Communications Expert: Fields)
1 48 11 255 IFIELD: PHRASE#
2
3 50 11 I IFIELD: LSC 50 12 I IFIELD: LP
4 50 13 I IFIELD: FC 50 14 I IFIELD: UA
5 50 15 I IFIELD: DEDLN 50 16 I IFIELD: DEDLY
6
7 52 11 I IFIELD: TC 52 12 I IFIELD: TX 52 13 I IFIELD: CSF
8 52 18 I IFIELD: BASE-EDL 52 29 I IFIELD: CPIC
9 52 19 I IFIELD: AET 52 20 I IFIELD: BET 52 21 I IFIELD: CET
10 52 22 I IFIELD: OPE 52 23 I IFIELD: FPE 52 24 I IFIELD: HPE
11 52 25 I IFIELD: MSW 52 26 3 IFIELD: VST-PTR
12
13 20 69 4 IFIELD: ZSTATUS 20 23 2 IFIELD: ZCOMM
14 17 17 3 IFIELD: CAPTAIN 17 29 3 IFIELD: COMM-OFF
15 16 29 1 IFIELD: ^CMC 16 11 15 IFIELD: ^NAME

AWK 9/16/85) (Communications Expert: Support AWK 3/06/85)
10 20 2C: OP# 10 15 2C: FP# 5 10 2C: NP# 4 7 2C: HP#
CASE (#PHRASES)
OBSEQUIOUS IS OP# FRIENDLY IS FP#
NEUTRAL IS NP# HOSTILE IS HP#
OTHERS NULL
HEAD: GET-PHRASE-LIMIT (--)
T: A-POSTURE @ (#PHRASES) RRND #A-PHRASES-LIMIT ! T;
CASE N>POSTURE
0 IS FRIENDLY 1 IS NEUTRAL 2 IS HOSTILE 3 IS FIGHT
OTHERS OBSEQUIOUS

0 (Communications Expert: Support AWK 2/21/85) (Communications Expert: Support AWK 3/06/85)
1 : ORIGINATOR>C (--)
2 (ORIGINATOR) 1.5# >CS TC CB CTTCOLOR ! ;
3 :A>ORIGINATOR (--)
4 (AORIGINATOR) 1.5# (ORIGINATOR) 1.5! A-POSTURE & POSTURE !
5 A-SUBJECT @ SUBJECT ! ' ?A-TALKING ! ;
6 HEAD: P>ORIGINATOR (--)
7 T: *COMM-OFF (ORIGINATOR) 1.5! P-POSTURE & POSTURE !
8 P-SUBJECT @ SUBJECT ! ' ?A-TALKING OFF T;
9 HEAD: PHRASE>C (--) T: (PHRASE) 1.5# >CS T;
10 HEAD: DELTA-NO (--)
11 T: A-DUES 1.5# >CS DEDELN +-@ ICLOSE T;
12 HEAD: DELTA-YES (--)
13 T: A-DUES 1.5# >CS DEDLY +-@ ICLOSE T;
14 HEAD: IA-SUBJECT T: A-SUBJECT ! T;
15

HEAD: EDL>POSTURE (--)
T: (AORIGINATOR) 1.5# >CS
EBL @ DUP AET CB < NOT
OVER BET CB < NOT +
SWAP CET CB < NOT + DUP ICLOSE
P-STRENGTH @ A-STRENGTH @ -
2DUP 5 > SWAP 3 = AND ROT 2 = ROT 15 ) AND DR 2* +
N>POSTURE A-POSTURE ! GET-PHRASE-LIMIT T;
:+'EDL (n --)
EDL @ + O MAX 100 MIN EDL ! EDL>POSTURE P-SUBJECT OFF
ALIEN-RACE @ 3 = A-POSTURE @ 2 = AND \ FRIENDLY Mechans?
IF (AORIGINATOR) 1.5# >CS \ if so their BASE-EDL
I BASE-EDL C! ICLOSE THEN ; \ is now FRIENDLY too.

0 (Communications Expert: Support AWK 7/23/85) (Communications Expert: Support AWK 7/18/85)
1
2 CASE POSTURE>AFIELD
3 2 IS FPE 8 IS HPE
4 OTHERS OPE
5
6 HEAD: POSTURE-EFFECT ( -- addr )
7 T: (AORIGINATOR) 1.5# >CS
8 P-POSTURE @ POSTURE>AFIELD +-@ ICLOSE T;
9
10 HEAD: (>BUTTON) (--)
11 T: XYSCAN DROP ?DUP IF NEW-BUTTON THEN T;
12 HEAD: >BUTTON ( -- ) T: BEGIN (>BUTTON) ?TRIG UNTIL T;
13 HEAD: CAPT: ( -- ) T: P>ORIGINATOR WHITE CTTCOLOR ! T;
14
15

HEAD: SET-OK-TIME (--)
T: TIME DB LAST-LEN @ 45 * \ 45 ms/char base reading rate
DUP 2/ ?A-TALKING * \ 22 ms/char for alien words
COMM-OFF-SKILL @ 250 // + \ % pro rata for xlation
O D+ OK-TALK-TIME D! T;

HEAD: SET-TIRED-TIME (--)
T: TIME DB 12000. D+ TIRED-TIME D! T;

HEAD: ?LOCKED-OUT (n -- f)
T: >R I 10 12 WITHIN
IF 0 101 RRND 40 < I BIT + (LOCK-OUT) @ OR (LOCK-OUT) ! THEN
R> BIT (LOCK-OUT) @ AND 0= 0= T;
0 (Communications: phrase search words
1
2 HEAD: FIND-PHRASE ( -- f )
3 T: 0 256 LEAST-USED !
4 BEGIN FC C@ LEAST-USED @ < LP C@ POSTURE C@ AND O> AND
5 LSC DB SPACIAL-CONTEXT @ AND O> AND
6 IF CI (PHRASE) 1.5! FC LEAST-USED ! DROP 1 THEN
7 INEXT ?FIRST
8 UNTIL T;
9
10 HEAD: ?SPACE<>SUBJ ( -- f )
11 T: SUBJECT @ DUP 1 = OVER 2 = OR SWAP 5 = OR NOT T;
12
13
14
15

AWK 2/25/85 ) (Communications Alien comm scrambler
HEAD: PAD+WORD ( addr cnt -- )
T: SWAP PAD PAD C@ + 1+ ROT DUP PAD CB + PAD C! CMOVE T;
HEAD: HASH-WORD ( addr cnt -- n )
T: 0 ROT ROT OVER + SWAP DO I C@ + 1 /LOOP T;
V: A-SYLLABLES 222 ALLOT
HEAD: MOVE-SYLLABLES ( -- )
T: A-SYLLABLES 224 BL FILL
ORIGINATOR>C VST- PTR 1.5B >C+S IOPEN
32 0 DO PHRASE$ 1+ COUNT HUFF> LSCAN
A-SYLLABLES I 7 + + OVER C@ I+ CMOVE INEXT
LOOP CDROP CDROP ICLOSE T;

0 (Communications: phrase search words
1
2 T: SUBJECT @ 51 OVER IFIND 0= SWAP ?LOCKED-OUT OR
3 ?A-TALKING SPACIAL-CONTEXT @ 2 = AND
4 IF ?SPACE<>SUBJ OR THEN
5 IF ?FIRST 51 5 IFIND DROP 5 SUBJECT ! THEN T;
6
7 HEAD: PHRASE-SEARCH ( -- )
8 T: 0. (PHRASE) 1.5!
9 ORIGINATOR>C ?CHILD
10 IF IOPEN FIND-SUBJECT ?CHILD
11 IF IOPEN FIND-PHRASE 0=
12 IF ICLOSE 5 SUBJECT ! FIND-SUBJECT IOPEN
13 FIND-PHRASE DROP THEN CDROP
14 THEN CDROP
15 THEN ICLOSE T;

AWK 2/25/85 ) (Communications Alien comm scrambler
HEAD: A-SYLL ( n -- addr cnt )
T: 7 * A-SYLLABLES + COUNT T;
HEAD: A-WORD ( n n' -- addr cnt )
T: PAD 64 BL FILL 0 PAD C!
ORIGINATOR>C MSW C@ >R ICLOSE
DUP R) MOD 2+ I DO
2DUP HASH-WORD I + 32 MOD A-SYLL PAD+WORD
LOOP
2DROP PAD COUNT T;
\ creates n for A-SYLL from addr & cnt of original word;
\ bases number of syllables on cnt of original word & MSW

0 (Communications: Buttons & Player actions
1
2 HEAD: COMM$ ( -- )
3 T: 58 FILE# ! 5 RECORD# ! T;
4 HEAD: ICOMM$ ( addr cnt -- )
5 T: IBTN SWAP CMOVE SET-CURRENT T;
6
7 HEAD: >RESPOND$ ( -- ) T: COMM$(" RESPOND")ICOMMS T;
8 HEAD: >HAILS ( -- ) T: COMM$(" HAIL " ICOMMS T;
9
10
11
12
13
14
15

AWK 2/26/85 ) (Communications Alien comm scrambler
EXIT
3 C; 3
CASE ORIG#>CREWM#
VELOX IS 1 THRYNN IS 2 ELOWAN IS 3
OTHERS 0
HEAD: ?RACE=ALIEN ( n -- f )
T: ALIEN-RACE @ ORIG#>CREWM! + BIT AND 0= 0= T;
HEAD: COMM-FACTOR ( -- n )
T: COMM-OFF-SKILL @
COMM-RACE @ BIT ?RACE=ALIEN 25 * +
P-RACES @ ?RACE=ALIEN 25 * + T;
0 (Communications Alien comm scrambler
AWK 11/16/85 ) (Communications Output mechanics AWK 11/04/85 )
HEAD: ?SCRAMBLE (addr cnt n n' -- f )
T: ?FOREIGN-LANGUAGE ?A-TALKING AND
2OVER * ABS 250 MOD (COMM-FACTOR) COMM-OFF-SKILL @ AND T;
HEAD: TERMINATE ( -- )
T: TERMINATED ON ITALK OFF 'CEX+WAX' EXTERNAL-EVENTS ! T;
HEAD: A>TERMINATE (n -- ) T: DROP TERMINATE T;
HEAD: WORD>CT (addr cnt -- )
T: ?DUP
IF DUP ?WORD-FIT 0=
IF CTSCROLL 0 & CTPOS. THEN
OVER CB ASCII . = CTX @ 0= OR NOT
IF SPACE THEN DUP CTX +! TYPE
ELSE DROP THEN T;

0 (Communications phrase connected actions
AWK 3/15/85 ) (Communications Output mechanics AWK 7/18/85 )
CASE ACTION-CASE (n n' -- )
0 IS +EDL 1 IS A>TERMINATE
HEAD: ACTION (n -- )
T: (ORIGINATOR) 1.5B (ADIRGINATOR) 1.5B D=
IF DUP 127 = OVER -127 = 2+ ACTION-CASE ELSE DROP THEN T;
HEAD: DO-UA ( -- ) T: PHRASE>C UA ++e ICLOSE >ACTION T;

0 (Communications Output mechanics
AWK 3/21/85 ) (Communications Output mechanics AWK 2/26/85 )
HEAD: -LEADING (addr cnt -- addr' cnt')
T: 2DUP 0 DO DUP CE BL =
IF I+ ELSE LEAVE THEN
LOOP >R SWAP I - + R> SWAP T;
HEAD: PARSE (addr cnt -- addr cnt cnt')
T: -LEADING
2DUP 1+ OVER + SWAP 0 ROT ROT DO
I CB BL = I+ I' = OR
IF DROP I 3 PICK - LEAVE THEN
LOOP
DUP 4 PICK + !+ ROT 3 PICK - I- 2SWAP T;
HEAD: +ICHAR (addr cnt -- addr+1 cnt-1 ) T: I- SWAP I+ SWAP T;
HEAD: )ENDOPTION (addr cnt -- addr' cnt')
T: BEGIN OVER CE ASCII = NOT OVER OS AND
WHILE +ICHAR
REPEAT +ICHAR T;
HEAD: OPTION$ (addr1 cnt1 addr2 cnt2 -- a1' c1' a2' c2' 0 )
T: +ICHAR P-QUES @ 9 =
IF 2DROP )ENDOPTION NULL THEN 0 T;
0 (Communications Output mechanics)
1
2 HEAD: YOU$ ( -- ) T; " YOUR" WORD>CT * RACE* T;
3 HEAD: OTHER$ ( -- ) T; " OTHER" WORD>CT * RACES* T;
4 HEAD: OEMPS ( -- )
5 T; " THE" WORD>CT " OLD" WORD>CT " EMPIRE" T;
6 HEAD: ANC$ ( -- ) T; " THE" WORD>CT " ANCIENTS" T;
7 HEAD: NO$ ( -- ) T; +ICHAR 0 T;

AWK 2/26/85
(Communications Output mechanics)
: (PHRASE>CT) ( addr cnt -- )
DUP LAST-LEN ! CTINIT 0 & CTPDS. CTCOLOR @ !COLOR
CTCNT OFF CTSCROLL CTCNT OFF
BEGIN PARSE SPECIAL ?SCRAMBLE
IF A-WORD THEN WORD>CT 1 CTX +! DUP 0<
UNTIL
2DROP CTSCROLL ;

HEAD: PHRASE>CT ( -- )
T; (PHRASE) 1.5@ OR
IF DO-UA CTCOLOR @ !COLOR PHRASE>C FC C@ !+ FC C! IOPEN
PHRASE@ 1+ COUNT HUFF> LSCAN COUNT (PHRASE>CT)
COROP ICLOSE
THEN T;

31

0 (Communications Output mechanics)
1
2 CASE (?SUBJ)
3 THEMSELVES IS YOU$ OTHER-RACES IS OTHER$
4 OLD-EMPIRE IS OEMPS ANCIENTS IS ANC$
5 OTHERS NO$
6
7 HEAD: ?SUBJ ( -- ) T; P-QUES @ (?SUBJ) T;
8
9 CASE SPECIAL-CASE
10 ASCII * IS CNANE ASCII & IS SNAME ASCII % IS ANAME
11 ASCII / IS ?SUBJ ASCII ( IS OPTION>
12 ASCII ) IS NO$ ASCII + IS ASHIP ascii # is no$
13 OTHERS 0

AWK 2/26/85
(Communications Output mechanics)
ASCII . C: XTRAIL
HEAD: -XTRAILING (addr cnt b -- addr' cnt')
T; ' XTRAIL ! ' XTRAIL CFA ' -TRAILING 14 + !
-TRAILING
' BL CFA ' -TRAILING 14 + ! T;
\ perform a -TRAILING where b is the delimiter instead of BL

HEAD: ?VINITIAL (addr -- f)
T; C@ DUP ASCII A = OVER ASCII E = OR OVER ASCII I = OR
OVER ASCII O = OR SWAP ASCII U = OR T;

HEAD: !A-SUBJECT+
T; !A-SUBJECT A>ORIGINATOR PHRASE-SEARCH PHRASE>CT 'KEY DROP T;

32

0 (Communications Output mechanics)
1
2 : SPECIAL ( addr cnt -- addr' cnt')
3 OVER C@ SPECIAL-CASE ?DUP
4 IF WORD>CT +ICHAR THEN ;
5
6
7
8
9
10
11
12
13
14
15

AWK 3/06/85
(Communications expert: actions EDL)
AWK 2/20/85
HEAD: +5>EDL ( -- ) T; 5 +!EDL T;
HEAD: -5>EDL ( -- ) T; -5 +!EDL T;
HEAD: +10>EDL ( -- ) T; 10 +!EDL T;
HEAD: -10>EDL ( -- ) T; -10 +!EDL T;
HEAD: +4/9>EDL ( -- )
T; #A-HAILS @ DUP 2 4 WITHIN SWAP DUP * * +!EDL T;
HEAD: 100>EDL ( -- ) T; 100 +!EDL T;

HEAD: YES>EDL ( -- ) T; DELTA-YES +!EDL T;
HEAD: NO>EDL ( -- ) T; DELTA-NO +!EDL T;
0 (Communications expert: actions EDL)
1
2 HEAD: NEW-POSTURE>EDL (--)
3 T: POSTURE-EFFECT +EDL
4 P-POSTURES P-POSTURE @ OVER @ OR SWAP !T;
5
6 HEAD: RESPONSE>EDL (--)
7 T: POSTURE-EFFECT +EDL O ?P-RESPOND !T;
9
9 HEAD: STATEMENT>EDL (--)
10 T: POSTURE-EFFECT #P-PHRASES Ce / +!EDL T;
11
12 HEAD: QUESTION>EDL (--)
13 T: ?NEW-QUESTION
14 IF POSTURE-EFFECT #F-PHRASES Ce / 2/ +!EDL
15 O ?NEW-QUESTION ! THEN T;

AWK 2/20/85) (Communications expert: actions AUXILIARY AWK 2/21/85)
HEAD: CALL-FOR-SHIPS (--)
T: I ?CALLED ! CAPT:
"CAPTAIN, I'M PICKING UP A TRANSMISSION, BUT IT'S NOT DIRECTED TOWARD US." (PHRASE>CT) T;
HEAD: SHIPS-ARRIVE (--)
T: ?CALLED OFF CAPT;
"CAPTAIN, MORE ALIEN SHIPS HAVE WARPED IN." (PHRASE>CT) T;
HEAD: SCAN-PLAYER (--)
T: I ?SCANNED ! CAPT;
"CAPTAIN WE'RE BEING SCANNED." (PHRASE>CT) T;

0 (Communications expert: actions TALKATIVENESS AWK 2/21/85)
1
2 HEAD: @TZ (-- n) T: A>ORIGINATOR ORIGINATORxC TX C# ICLOSE T;
3 HEAD: !XTALK (n1 n2 --) T: @TZ SWAP */ 100 MIN XTALK !T;
4 HEAD: !XTALK (n -- ) T: !XTALK !T;
5
6 HEAD: 1.5TX (-- ) T: 3 2 *!XTALK T;
7 HEAD: 2*TX (-- ) T: 2 1 *!XTALK T;
8 HEAD: 2.5TX (-- ) T: 5 2 *!XTALK T;
9 HEAD: 1*TX (-- ) T: 1 1 *!XTALK T;
10 HEAD: 0.5*TX (-- ) T: 1 2 *!XTALK T;
11
12 HEAD: 70>TX (-- ) T: 70 !XTALK T;
13 HEAD: 100>TX (-- ) T: 100 !XTALK T;
14 HEAD: 0>TZ (-- ) T: 0 !XTALK T;
15

(Communications expert: actions COMMUNICATIONS AWK 7/24/85)
V: ?COMM-BTNS ?COMM-BTNS OFF
HEAD: HAIL (--)
T: I !A-SUBJECT+
1 #A-HAILS +! SET-TIRED-TIME SET-OK-TIME 2 HAULER !
>RESPOND ?COMM-BTNS @
IF 5 0 .ABTN THEN +4/9)EDL T;
HEAD: RESPOND (--)
T: 2 !A-SUBJECT+
1 #A-PHRASES +! SET-OK-TIME T;
HEAD: ANSWER (--)
T: P-QUES # !A-SUBJECT+
1 #A-PHRASES +! SET-OK-TIME P-QUES OFF T;

0 (Communications expert: actions AUXILIARY AWK 2/21/85)
1 HEAD: RAISE-SHIELDS (--)
2 T: I ?A-SHIELDS-UP ! CAPT;
3 "CAPTAIN, THEY'VE RAISED THEIR SHIELDS." (PHRASE>CT) T;
4
5 HEAD: LOWER-SHIELDS (--)
6 T: ?A-SHIELDS-UP OFF CAPT;
7 "CAPTAIN, THEY'VE LOWERED THEIR SHIELDS." (PHRASE>CT) T;
8
9 HEAD: ARM-WEAPONS (--)
10 T: I ?A-WEAPONS-ARMED ! CAPT;
11 "CAPTAIN, THEY'VE ARMED THEIR WEAPONS." (PHRASE>CT) T;
12
13 HEAD: DISARM-WEAPONS (--)
14 T: ?A-WEAPONS-ARMED OFF CAPT;
15 "CAPTAIN, THEY'VE DIS-ARMED THEIR WEAPONS." (PHRASE>CT) T;

(Communications expert: actions COMMUNICATIONS AWK 7/19/85)
HEAD: STATEMENT (--)
T: 13 !A-SUBJECT+ 1 #A-PHRASES +! SET-OK-TIME T;
HEAD: QUESTION (--)
T: 14 !A-SUBJECT+
(PHRASE) 1.SQ A-QUES 1.S!
1 #A-PHRASES +! SET-TIRED-TIME SET-OK-TIME
1 ?WAITING-FOR-ANSWER ! 10 .BTN-TEXT INIT-BUTTON
1 #A-HAILS ! 'KEY DROP T;
0 (Communications expert: actions COMMUNICATIONS AWK 2/22/85) (Communications expert: conditions AWK 2/21/85)
1
2 HEAD: TIRED-OF-WAITING (-- f)
3 T: 6 !A-SUBJECT+ SET-TIRED-TIME SET-OK-TIME ! #A-HAILS +! T;
4
5 HEAD: TIRED-OF-TALKING (-- f)
6 T: 15 !A-SUBJECT+ TERMINATE T;
7
8
9
10
11
12
13
14
15

HEAD: @XSTATUS (-- n)
T: *SHIP )C+S XSTATUS # ICLOSE T;
HEAD: !XSTATUS (n --)
T: *SHIP )C+S XSTATUS ! ICLOSE T;

HEAD: ?SHIELDS-UP (-- f) T: @XSTATUS Ce B AND O= O= T;
HEAD: ?SHIELD-FLAG (-- f)
T: @XSTATUS DUP 16 AND O= O= SWAP -17 AND !XSTATUS T;
HEAD: ?WEAPONS-ARMED (-- f) T: @XSTATUS Ce I AND T;
HEAD: ?WEAPON-FLAG (-- f)
T: @XSTATUS DUP 32 AND O= O= SWAP -33 AND !XSTATUS T;

0 (Communications expert: conditions AWK 2/21/85) (Communications expert: conditions AWK 2/21/85)
1
2 HEAD: ?RACE (-- f)
3 T: ALIEN-RACE @ >R
4 I ELOWAN = I GAZURTOID = OR I MECHAN = OR
5 I SPEMIN = OR I THRYNN = OR I VELOX = OR R UHLEK = OR T;
7 HEAD: ?OBSEQUIOUS (-- f) T: A-POSTURE Ce 1 = T;
8 HEAD: ?FRIENDLY (-- f) T: A-POSTURE Ce 2 = T;
9 HEAD: ?NEUTRAL (-- f) T: A-POSTURE Ce 4 = T;
10 HEAD: ?HOSTILE (-- f) T: A-POSTURE Ce 8 = T;
11 HEAD: ?FIGHT (-- f) T: A-POSTURE Ce 16 = T;
12
13 HEAD: ?TALKATIVENESS (-- f) T: %TALK @ O= O= T;
14 HEAD: ?TIRED-OF-TALKING (-- f)
15 T: #A-PHRASES @ #A-PHRASES-LIMIT @ < NOT T;

HEAD: ?P-HAILED (-- f) T: HAILED @ 1 = T;
HEAD: ?A-HAILED (-- f) T: HAILED @ 2 = T;
HEAD: ?TIRED-OF-WAITING (-- f) TIRED-TIME D@ TIME D@ D@ ;
HEAD: ?OK-TO-TALK (-- f) T: OK-TALK-TIME D@ TIME D@ D@ T;
HEAD: ?P-STATEMENT (-- f) T: P-SUBJECT Ce 13 = T;
HEAD: ?HAS-QUESTIONED (-- f) T: P-QUES @ O= O= T;
HEAD: ?NEW-POSTURE (-- f)
T: P-POSTURE @ P-POSTURES @ AND O= T;

0 (Communications expert: conditions AWK 2/21/85) (Communications expert: conditions AWK 2/21/85)
1
2 HEAD: ?CALL (-- f) T: 0 100 RRND O= T;
3 HEAD: ?SCAN (-- f) T: 0 100 RRND O= T;
4 HEAD: ?ARRIVE (-- f) T: 0 100 RRND O= T;
5
6 HEAD: ?WANT-TO-TALK (-- f)
7 T: 0 100 RRND %TALK @ < \ chance of talking
8 0 20 RRND O= AND T; \ 1 out of 20 loops
9
10
11 HEAD: ?REPEAT (-- f) T: #A-HAILS @ 3 < T;
12
13
14
15

HEAD: ?<3SHIPS (-- f) T: #A-SHIPS @ 3 < T;
HEAD: ?IN-COMM (-- f)
T: #P-PHRASES Ce O> #A-PHRASES Ce O> OR TERMINATED @ O= AND T;
HEAD: ?TERMINATED (-- f)
T: TERMINATED @ A-POSTURE @ 16 = OR T;
0 (Communications expert: conditions)
1
2 HEAD: ?MAKE-STATEMENT ( -- f )
3 T: 0 2 RND 0= 13 + 'A-SUBJECT A>ORIGINATOR PHRASE-SEARCH
4 SUBJECT @ 14 = LEAST-USED @ 0= AND NOT I;
5
6 HEAD: ?CAN-SURRENDER ( -- f )
7 T: (AORIGINATOR) 1.5e >C+S CSF C# ICLOSE T;
8
9 HEAD: ?SURRENDER ( -- f )
10 T: ?IN-COMM ?CAN-SURRENDER AND ?OBSEQUIOUS AND I;
11
12
13
14
15

(Communications expert: rules TALKATIVENESS)
AWK 2/21/85

RULE: ?IN-COMM FALSE ?TERMINATED FALSE ?OBSEQUIOUS TRUE
?P-HAILED FALSE --> 2+T2
RULE: ?IN-COMM FALSE ?TERMINATED FALSE ?OBSEQUIOUS TRUE
?P-HAILED TRUE --> 2.5+T1
RULE: ?IN-COMM TRUE ?CAN-SURRENDER TRUE ?TIRED-OF-TALKING FALSE
--> 70>T2
RULE: ?IN-COMM TRUE ?OBSEQUIOUS FALSE ?TIRED-OF-TALKING FALSE
--> 70>T2
RULE: ?IN-COMM TRUE ?CAN-SURRENDER TRUE ?OBSEQUIOUS TRUE
?TIRED-OF-TALKING FALSE --> 0>T2
RULE: ?IN-COMM TRUE ?TIRED-OF-TALKING TRUE --> 0>T2

0 (Communications expert: rules EDL)
1
2 12 12 EXPERT <EDL>
3
4 RULE: ?SHIELD-FLAG TRUE ?SHIELDS-UP TRUE --> +5>EDL
5 RULE: ?SHIELD-FLAG TRUE ?SHIELDS-UP FALSE --> -5>EDL
6 RULE: ?WEAPON-FLAG TRUE ?WEAPONS-ARMED TRUE --> +10>EDL
7 RULE: ?WEAPON-FLAG TRUE ?WEAPONS-ARMED FALSE --> -10>EDL
8 RULE: ?P-HAILED TRUE ?NEW-POSTURE TRUE --> NEW-POSTURE>EDL
9 RULE: ?P-STATEMENT TRUE --> STATEMENT>EDL
10 RULE: ?HAS-QUESTIONED TRUE ?NEW-QUESTION TRUE --> QUESTION>EDL
11 RULE: ?P-RESPOND TRUE --> RESPOND>EDL
12 RULE: ?FIRED-WEAPONS TRUE --> 100>EDL
13 CR ." EDL #conds=" COND-CNT ?

(Communications expert: rules TALKATIVENESS)
AWK 2/21/85

RULE: ?IN-COMM FALSE ?TERMINATED TRUE ?OBSEQUIOUS FALSE
--> 0>T2
RULE: ?IN-COMM FALSE ?TERMINATED TRUE ?CAN-SURRENDER FALSE
--> 0>T2
RULE: ?IN-COMM FALSE ?TERMINATED TRUE ?HAS-SURRENDERED TRUE
--> 0>T2
RULE: ?IN-COMM FALSE ?TERMINATED TRUE ?OBSEQUIOUS TRUE
?CAN-SURRENDER TRUE ?HAS-SURRENDERED FALSE --> 100>T1
.* TALK #conds=" COND-CNT ?

0 (Communications expert: rules AUXILLARY)
AWK 2/21/85
16 11 EXPERT <AUX>

RULE: ?IN-COMM FALSE ?A-SHIELDS-UP FALSE ?FRIENDLY FALSE
?SURRENDER FALSE --> RAISE-SHIELDS
RULE: ?IN-COMM FALSE ?A-SHIELDS-UP TRUE ?FRIENDLY TRUE
--> LOWER-SHIELDS
RULE: ?A-SHIELDS-UP TRUE ?SURRENDER TRUE --> LOWER-SHIELDS
RULE: ?A-WEAPONS-ARMED TRUE ?FRIENDLY FALSE ?NEUTRAL FALSE
--> ARM-WEAPONS
RULE: ?A-WEAPONS-ARMED TRUE ?HOSTILE FALSE ?OBSEQUIOUS FALSE
?FIGHT FALSE --> DISARM-WEAPONS
0 (Communications expert: rules AUXILLARY    AWK 2/21/85 )
1
2 RULE: ?A-WEAPONS-ARMED TRUE ?SURRENDER TRUE --> DISARM-WEAPONS
3 RULE: ?CALL TRUE ?CALLED FALSE ?RACE TRUE ?<3SHIPS TRUE
4   ?FRIENDLY FALSE ?NEUTRAL FALSE ?SURRENDER FALSE
5   --> CALL-FOR-SHIPS
6 RULE: ?CALLED TRUE ?ARRIVE TRUE --> SHIPS-ARRIVE
7 RULE: ?RACE TRUE ?SCAN TRUE ?SCANNED FALSE --> SCAN-PLAYER
8
9 ." AUX #conds=" COND-CNT ?
10
11
12
13
14
15

(Communications expert: rules COMMUNICATIONS    AWK 2/22/85 )
RULE: ?IN-COMM TRUE ?WAS-QUESTIONED TRUE ?OK-TO-TALK TRUE ?TIRED-OF-TALKING FALSE --> ANSWER
RULE: ?IN-COMM TRUE ?TIRED-OF-TALKING TRUE ?OK-TO-TALK TRUE ?WAITING-FOR-ANSWER FALSE --> TIRED-OF-TALKING
RULE: ?IN-COMM TRUE ?TALKATIVENESS FALSE ?TIRED-OF-TALKING FALSE --> TERMINATE
." COMM #conds=" COND-CNT ? CR

(Communications expert: rules COMMUNICATIONS    AWK 2/22/85 )
HEAD: P-PHRASE ( -- )
T: P>ORIGINATOR PHRASE-SEARCH PHRASE)CT
P-SUBJECT ê I = NOT #P-PHRASES +! SET-OK-TIME T;

0 (Communications expert: rules COMMUNICATIONS    AWK 2/22/85 )
1
2 [IJ 12 EXPERT <COMM>
3
4 RULE: ?IN-COMM FALSE ?P-HAILED FALSE ?WANT-TO-TALK TRUE
5   ?OK-TO-TALK TRUE ?A-HAILED FALSE --> HAIL
6
7 RULE: ?IN-COMM FALSE ?A-HAILED TRUE ?WANT-TO-TALK TRUE
8   ?OK-TO-TALK TRUE ?TIRED-OF-WAITING TRUE ?REPEAT TRUE
9   --> HAIL
10
11 RULE: ?IN-COMM FALSE ?P-HAILED TRUE ?WANT-TO-TALK TRUE
12   ?OK-TO-TALK TRUE --> RESPOND
13
14
15

(Communications: Buttons & Player actions    AWK 2/26/85 )

0 (Communications expert: rules COMMUNICATIONS    AWK 2/22/85 )
1
2 RULE: ?IN-COMM TRUE ?WANT-TO-TALK TRUE ?WAS-QUESTIONED FALSE
3   ?OK-TO-TALK TRUE ?MAKE-STATEMENT TRUE
4   ?WAITING-FOR-ANSWER FALSE ?TIRED-OF-TALKING FALSE
5   --> STATEMENT
6
7 RULE: ?IN-COMM TRUE ?WANT-TO-TALK TRUE ?WAS-QUESTIONED FALSE
8   ?OK-TO-TALK TRUE ?MAKE-STATEMENT FALSE
9   ?WAITING-FOR-ANSWER FALSE ?TIRED-OF-TALKING FALSE
10   --> QUESTION
11
12 RULE: ?IN-COMM TRUE ?WAITING-FOR-ANSWER TRUE ?OK-TO-TALK TRUE
13   ?TIRED-OF-WAITING TRUE ?REPEAT TRUE --> TIRED-OF-WAITING
0 (Communications: Buttons & Player actions) AWK 2/26/85 ) (Communications: Buttons & Player actions AWK 2/26/85 )
HEAD: >P-POSTURE ( -- )
T: 8 .BTN-TEXT INIT-BUTTON >BUTTON
3 THIS-BUTTON @ - DUP 3 = + BIT P-POSTURE !
5 ?IN-COMM 4 * + .BTN-TEXT INIT-BUTTON T;

CASE (>QUESTION)
0 IS THEMSELVES 1 IS OTHER-RACES
2 IS OLD-EMPIRE 3 IS ANCIENTS
OTHERS GEN'L-INFO

HEAD: >QUESTION ( -- )
T: 11 .BTN-TEXT INIT-BUTTON >BUTTON ! ' ?NEW-QUESTION !
THIS-BUTTON e (>QUESTION) P-QUES ! 14 P-SUBJECT ! P-PHRASE
9 .BTN-TEXT INIT-BUTTON T;

0 (Communications: Buttons & Player actions) AWK 2/26/85 ) (Communications: Buttons & Player actions AWK 7/23/85 )
HEAD: >STATEMENT ( -- ) T: 13 P-SUBJECT ! P-PHRASE T;

CASE (COMM-MENU)
0 IS >STATEMENT 1 IS >QUESTION 2 IS >P-POSTURE
OTHERS TERMINATE

HEAD: >YES ( -- ) T: YES>EDL " YES." (PHRASE>CT) T;
HEAD: >NO ( -- ) T: NO>EDL " NO." (PHRASE>CT) T;
HEAD: >IMPATIENT ( -- ) T: A-POSTURE @ 2* '!EDL T;
HEAD: >TERMINATE ( -- )
T: >IMPATIENT TERMINATE T;

CASE YES/NO-CASE
0 IS >YES 1 IS >NO 2 IS >TERMINATE
OTHERS >IMPATIENT

0 (Communications: Buttons & Player actions) AWK 2/26/85 ) (Communications: Buttons & Player actions AWK 10/10/85 )
HEAD: >HAIL ( -- )
T: >P-POSTURE ! P-SUBJECT ! P-PHRASE ! HAILER ! 5 .BTN-TEXT T;

HEAD: >RESPOND ( -- )
T: >P-POSTURE
2 P-SUBJECT ! P-PHRASE ' ?P-RESPOND ON #A-HAILS OFF T:

: EDL+AUX ( -- )
' <AUX> DISTRACT <AUX> DROP
' <EDL> DISTRACT <EDL> DROP ;

: COMM-EXPERTS ( -- )
EDL+AUX
' <TALK> DISTRACT <TALK> DROP
' <COMM> DISTRACT <COMM> DROP ;
Communications: Buttons & Player actions

HEAD: .COMM-PIC ( -- )
T: >MAINVIEW DARK >DISPLAY V>DISPLAY
(AORIGINATOR) 1.58 )C+S CPIC DB ?DUP
IF 4 191 POS. HBUF-SEG @ SWAP FILE<
HBUF-SEG @ .HYBRID MODULE
THEN ICLOSE T;

Communications: Buttons & Player actions

HEAD: COMM-LOOP1 ( -- )
\ comm loop while conversation is one-sided ie before a RESPOND
.BTN-TEXT INIT-BUTTON (STOP-COMM) OFF ?COMM-BTNS ON
BEBIN (AORIGINATOR) 1.58 OR
IF COMM-EXPERTS THEN (>BUTTON) ?TRIG
IF THIS-BUTTON @ (COMM-BTN) THEN
#P-PHRASES #A-PHRASES @ OR (AORIGINATOR) 1.58 DO= NOT AND
IF COMM-LOOP2
>MAINVIEW DARK >DISPLAY V>DISPLAY
WHITE !COLOR "COMMUNICATIONS HAVE BEEN TERMINATED".TTY
THEN (STOP-COMM) @
UNTIL 0 .BTN-TEXT ?COMM-BTNS OFF
CLR-BUTTONS BLUE 4 .HIGHLIGHT 4 THIS-BUTTON ;
?COMM-BTNS OFF

Communications: Buttons & Player actions

HEAD: COMM-LOOP2 ( -- )
\ comm loop after someone has RESPONDED
T: .COMM-PIC 9 .BTN-TEXT INIT-BUTTON 'COMM @ MODULE
BEGIN COMM-EXPERTS (>BUTTON) ?TRIG
?WAITING-FOR-ANSWER ?TIREDF-OF-WAITING AND ?REPEAT NOT AND OR
IF THIS-BUTTON @ ?WAITING-FOR-ANSWER
IF ?WAITING-FOR-ANSWER OFF ?REPEAT NOT 3 + +
CAPT: YES/NO-CASE #A-HAILS OFF
9 .BTN-TEXT INIT-BUTTON ELSE (COMM-MENU)
THEN
THEN ?TERMINATED
UNTIL
#A-PHRASES OFF #P-PHRASES OFF HAILER OFF >HAIL$
5 .BTN-TEXT INIT-BUTTON TRIG OFF T;

Communications: Initialization routines

HEAD: INIT-ACOMM ( i -- )
T: (AORIGINATOR) 1.5!
TIME DB OK-TALK-TIME DB TERMINATED OFF
'7A=WEAPONS-ARMED OFF '7A-SHIELDS-UP OFF 14 'A-SUBJECT
A-STRENGTH OFF #A-PHRASES OFF #A-HAILS OFF A>ORIGINATOR
/ORIGINATOR>C TX CB JTAALK ! BASE-EDL C@ EDL @ EDL;POSTURE
#INST-SPECIES-DUP #ALIEN-RACE ! ?CHILD
(IF 1 = 2 = OR 1 = OR
6 9 WITHIN OR DUP \ alien race = 1/2/4/6/7/B
IF MOVE-SYLLABLES THEN ?FOREIGN-LANGUAGE !
(ENCOUNTER) 1.58 ZOUP
15 AND A-WORD 15 MIN OVER I- C! J- A-SHIP $!
SWAP 15 AND A-WORD 15 MIN OVER I- C! J- A-CAPT $!
ELSE TERMINATED ON THEN ICLOSE T;

Communications: Initialization routines

HEAD: INIT-GCOMM ( -- )
T: P-STRENGTH OFF (LOCK-OUT) OFF 'NEW-QUESTION OFF
?SCANNED OFF ?CALLED OFF ?P-RESPOND OFF
P-POSTURES OFF ?FIRED-WEAPONS OFF ?WAITING-FOR-ANSWER OFF
HAILER OFF #P-PHRASES OFF
P-SUBJECT OFF P-GUES OFF
?HAS-SURRENDERED OFF P-RACES OFF COMM-RACE OFF
*ASSIGN-CREW )C+S CAPTAIN 1.58 )C+S
^NAME P-CAPT $! ICLOSE COMM-OFF 1.58 )C+S
^CMC DB COMM-OFF-SKILL ! #INST-SPECIES COMM-RACE ! ICLOSE
0 CAPTAIN 18 + CAPTAIN DO I 1.58 )C+S
#INST-SPECIES I+ BIT OR ICLOSE
3 +LOOP ICLOSE P-RACES !
*SHIP )C+S ^NAME P-SHIP $! ICLOSE T;
0 (Communications: Initialization routines
AWK 8/13/85) (------------------Communications Overlay Suffix-------------------)
2 HEAD: INIT-MCOMM (--)
3 T: ALIEN-RACE @ DUP 1+ BIT
4 P-RACES @ AND 0> 25 * SWAP \ +50 for same race on crew
5 COMM-RACE @ = 25 * + \ +50 more for same race comm off
6 ALIEN-RACE @ 6 = \ Is alien a Spemin?
7 4 ' ov?ARTIFACT MODULE AND \ and is Whining Orb on board?
8 250 * + \ if so, +250
9 COMM-OFF-SKILL @ + 250 MIN COMM-OFF-SKILL ! T;
DISPOSE
CLOSE-OVERLAY SAVE-BUFFERS
93 OVERLAY COMM-OV
COMM-OV
FORTH DEFINITIONS

0 (Communications: Initialization routines
AWK 8/13/85) (Suffix Continued
: ovINIT-COMM (originator-iaddr spacial-ctxt -- )
COMM-OV COMM-VOC INIT-COMM SAVE-OVERLAY ;
: U-COMM (--) COMM-OV COMM-VOC COMM-LOOP1 SAVE-OVERLAY ;
: COMM-EXPERTS (--)
COMM-OV COMM-VOC COMM-EXPERTS SAVE-OVERLAY ;
?TOW COMM-OV COMM-VOC ?TIRED-OF-WAITING ;
A>0 COMM-OV COMM-VOC A>ORIGINATOR SAVE-OVERLAY ;
D>0C COMM-OV COMM-VOC ORIGINATOR>C SAVE-OVERLAY ;
ov+!EDL COMM-OV COMM-VOC +!EDL SAVE-OVERLAY ;
P>CT COMM-OV COMM-VOC (PHRASE>C) SAVE-OVERLAY ;
ovEDL+AUX COMM-OV COMM-VOC EDL+AUX SAVE-OVERLAY ;
mCOMM-EXPERTS' COMM-EXPERTS MODULE ;
mEDL+AUX ' ovEDL+AUX MODULE ;
\ mCOMM-EXPERTS CEX+ ! mEDL+AUX CEX !
OV-CANCEL