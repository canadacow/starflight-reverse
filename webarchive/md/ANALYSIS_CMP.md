0 ( ----------------------Analysis Overlay Prefix--------
1 ( Science Officer's Analysis                A
2 ( Science Officer's Analysis fields          A
3 ( Science Officer's Analysis .OBJECT        A
4 ( Science Officer's Analysis .OBJECT        A
5 ( Science Officer's Analysis .SIZE ?CERTAIN A
6 ( Science Officer's Analysis .TYPE          A
7 ( Science Officer's Analysis .SHIELDS .ACCEL A
8 ( Science Officer's Analysis .WEAP.objects  A
9 ( Science Officer's Analysis .ORBIT         A
10 ( Science Officer's Analysis .SURF         A
11 ( Science Officer's Analysis .GRAV .ATMO   A
12 ( Science Officer's Analysis .WEATH        A
13 ( Science Officer's Analysis .SPEC .ECOS   A
14 ( Science Officer's Analysis .STABLE       A
15 ( Science Officer's Analysis               A
16 ( Science Officer's Analysis               A
17 ( ----------------------Analysis Overlay Suffix--------
0 (----------------------Analysis Overlay Prefix-------------------9/6/85) ( Science Officer's Analysis .OBJECT
1 VOCABULARY ANALYZE-VOC IMMEDIATE
2 107 OPEN-OVERLAY
3 ANALYZE-VOC DEFINITIONS
4 1500 TRANS-ALLOT NEWT-DP

HEAD: .UKN ( -- ) T: ." UNKNOWN" T;
HEAD: OBI.1 ( -- ) T: ." VESSEL" T;
HEAD: OBI.3 ( -- ) T: ." LIFEFORM" T;

CASE (.VESSEL)
22 IS OBI.3 \ Minstrel
20 IS .UKN \ Mysterion
OTHERS OBI.1 \ Vessels, Probes

HEAD: .VESSELS ( { object -- object } )
T: @INST-SPECIES (.VESSEL) T;

AWK 9/6/85 )

0 ( Science Officer's Analysis
1 ASCII . C: XTRAIL
2 HEAD: -XTRAILING ( addr cnt b -- addr' cnt' )
5 T: ' XTRAIL ! ' XTRAIL CFA '-TRAILING 14 + !
6 -TRAILING
7 ' BL CFA '-TRAILING 14 + ! T;
8

HEAD: .OBJECT ( inst-class -- ) \ output Analysis Line |
25 IS .VESSELS \ vessels, probes, lifeforms
24 IS OBI.5 \ debris
32 IS OBI.6 \ planets
23 IS OBI.7 \ star
OTHERS .UKN \ unknown

HEAD: .OBJECT ( f { object -- object } )
T: BLUE !COLOR IF ." ANALYSIS OF LAST SENSOR READING:"
CTCR ." OBJECT:" THEN WHITE !COLOR @INST-CLASS (.OBJECT) T;

AWK 10/21/85 ) ( Science Officer's Analysis .OBJECT
AWK 10/22/85 )
HEAD: OBI.5 ( -- ) T: ." DEBRIS" T;
HEAD: OBI.6 ( -- ) T: ." PLANET" T;
HEAD: OBI.7 ( -- )
T: BLUE !COLOR ." STELLAR PARAMETERS" WHITE !COLOR T;

CASE (.OBJECT) ( inst-class -- ) \ output Analysis Line |
25 IS .VESSELS \ vessels, probes, lifeforms
24 IS OBI.5 \ debris
32 IS OBI.6 \ planets
23 IS OBI.7 \ star
OTHERS .UKN \ unknown

HEAD: .OBJECT ( f { object -- object } )
T: BLUE !COLOR IF ." ANALYSIS OF LAST SENSOR READING:"
CTCR ." OBJECT:" THEN WHITE !COLOR @INST-CLASS (.OBJECT) T;

AWK 10/23/85 ) ( Science Officer's Analysis .SIZE ?.CERTAIN AWK 10/17/85 )
HEAD: .SIZE ( { object -- object } )
T: CTCR
VES-MASS @ *SHIP >+5 IMASS @ ICLOSE
SWAP 0 3 PICK U/MOD 0 .R ." "
10 * OVER /MOD 0 .R 10 * OVER /MOD 0 .R 10 * SWAP /
." TIMES THE SIZE OF OUR SHIP." T;

HEAD: ?.CERTAIN ( -- f )
T: WHITE !COLOR *ASSIGN-CREW)C+S SCI-OFF 1.5e )C+S
200 *SCI DB - O MAX 0 200 RND > CDROP ICLOSE DUP 0=
IF ." NOT CERTAIN" THEN T;

HEAD: HEADER T: CTCR BLUE !COLOR T;
0 (Science Officer's Analysis .TYPE) AWK 10/17/85 ) (Science Officer's Analysis .ORBIT AWK 10/22/85 )
1
2 HEAD: TY1 (--) T: ."TRANSPORT" T;
3 HEAD: TY2 (--) T: ."SCOUT" T;
4 HEAD: TY3 (--) T: ."WARSHIP" T;
5
6 CASE (.TYPE)
7 1 IS TY1 2 IS TY2 3 IS TY3
8 OTHERS .UKN
9
10 HEAD: .TYPE ((object -- object))
11 T: HEADER ." TYPE: " ?.CERTAIN
12 IF VES-CLASS C@ (.TYPE) THEN T;

(Science Officer's Analysis .SURF AWK 10/17/85 )
HEAD: SR1 (--) T: ."GAS" T;
HEAD: SR2 (--) T: ."LIQUID" T;
HEAD: SR3 (--) T: ."FROZEN" T;
HEAD: SR4 (--) T: ."ROCK" T;
HEAD: SR5 (--) T: ."MOLTEN" T;
CASE (.SURF)
1 IS SR1 2 IS SR2 3 IS SR3 5 IS SR4 4 IS SR5
OTHERS .UKN
HEAD: .SURF ((object -- object))
T: HEADER ."PREDOMINANT SURFACE: " ?.CERTAIN
IF PLAN-SURFTYPE C@ (.SURF) THEN T;

0 (Science Officer's Analysis .SHIELDS .ACCEL AWK 10/17/85 ) (Science Officer's Analysis .SURF AWK 10/17/85 )
1
2 HEAD: .NONE T: ."NONE" T;
3
4 HEAD: .SHIELDS ((object -- object))
5 T: HEADER ." SHIELDS: " ?.CERTAIN
6 IF VES-SHIELDPTS @ ?DUP \ have shield points?
7 IF VES-PERSONALITY C@ 2 = NOT \ not Gazurtoid?
8 IF ." CLASS" 200 / .."EQUIVALENT" ELSE DROP .UKN THEN
9 ELSE ."APPARENT" THEN
10 THEN T;
11
12 HEAD: .ACCEL ((object -- object))
13 T: HEADER ." ACCELERATION: " ?.CERTAIN
14 IF VES-ACCEL C@ ."6" THEN T;

0 (Science Officer's Analysis .WEAP.objects AWK 10/21/85 ) (Science Officer's Analysis .GRAV .ATMO AWK 10/17/85 )
1 HEAD: .WEAP ((object -- object)) .
2 T: HEADER ." WEAPON STATUS: " ?.CERTAIN
3 IF VES-LASER @ 0=
4 IF ."NOT" THEN ."ARMED"
5 THEN T;
6
7 HEAD: .DELEM (n--)
8 T: DUP VES-DEBRIS+ C@
9 IF ?DUP IF VES-LASER +2 C@ ELSE 21 THEN RECORD! 26 FILE#!
10 ELEM-NAMES 16 ASCII .-TRAILING TYPE SET-CURRENT
11 CTER 13 SPACES THEN T;
12
13 HEAD: .CONSIT ((object -- object))
14 T: HEADER ." CONSTITUENTS: " ?.CERTAIN
15 IF 0 .DELEM 1 .DELEM 2 .DELEM 3 .DELEM THEN T;
HEAD: .GRAV ((object -- object))
T: HEADER ." GRAVITY: " ?.CERTAIN
IF GRAVITY C@ 10 /MOD 0 .R ."." ."6" THEN T;
HEAD: ATM2 T: ."THIN" T; HEAD: ATM1 T: ."VERY" ATM2 T;
HEAD: ATM3 T: ."MODERATE" T; HEAD: ATM4 T: ."THICK" T;
HEAD: ATM5 T: ."VERY" ATM4 T;
CASE (.ATMO)
1 IS ATM1 2 IS ATM2 3 IS ATM3 4 IS ATM4 5 IS ATM5
OTHERS .NONE
HEAD: .ATMO ((object -- object))
T: HEADER ." ATMOSPHERIC DENSITY: " ?.CERTAIN
IF ATMO-DENSITY C@ (.ATMO) THEN T;
0 ( Science Officer's Analysis .WEATH )
1
2 HEAD: WTH1 ( -- ) T; ." CALM" T;
3 HEAD: WTH2 ( -- ) T; ." MODERATE" T;
4 HEAD: WTH3 ( -- ) T; ." VIOLENT" T;
5 HEAD: WTH4 ( -- ) T; ." VERY " WTH4 T;
6
7 CASE (.WEATH)
8   1 IS WTH1   2 IS WTH2   3 IS WTH3   4 IS WTH4
9 OTHERS .NONE
10
11 HEAD: .WEATH ( { object -- object } )
12 T: HEADER ." GLOBAL WEATHER: " ?.CERTAIN
13 IF ATMO.ACTIVITY (B .WEATH) THEN T;
14

0 ( Science Officer's Analysis .SPEC .ECOS )
1 HEAD: .SPECTRAL ( { object -- object } )
2 T: HEADER ." SPECTRAL CLASS: "
3   WHITE !COLOR !INST-SPECIES EXIT T;
4
5 V: SPEC-TABLE -2 DP +!
6 ASCII M C, ASCII K C, ASCII G C, ASCII F C,
7 ASCII A C, ASCII B C, ASCII O C,
8
9 HEAD: SPEC>ECOS ( n -- n' )
10 T: R 2 7 0 DO 1+ SPEC-TABLE I + C@ J =
11 IF LEAVE THEN LOOP R) DROP T;
12
13 HEAD: .ECOS ( { object -- object } )
14 T: HEADER ." ECOSPHERE: " !INST-SPECIES SPEC>ECOS DUP
15 WHITE !COLOR 2- . ." = " 8 MIN . T;

0 ( Science Officer's Analysis .STABLE )
1
2 HEAD: .STABLE ( -- )
3 T: HEADER ." CONDITION: " ?.CERTAIN
4 IF FLARE-DATE @ STARDATE @ ->R I 0 2001 WITHIN NOT
5 IF ." STABLE " I OS
6 IF ." (POST-FLARE)*" THEN
7 ELSE I 1000 >
8   IF ." SLIGHTLY UNSTABLE"
9   ELSE ." UNSTABLE - ESTIMATED TIME TO FLARE:"
10   CTCR I ." ARTH DAYS." THEN
11 THEN R) DROP
12 THEN T;
13
14

AWK 10/17/85 ) ( Science Officer's Analysis AWK 10/17/85 )
HEAD: .MINSTREL ( -- ) T; .SIZE .ACCEL T;
HEAD: .DEBRIS ( -- ) T; .CONSTIT T;
HEAD: .V/P ( -- ) T; .TYPE .SIZE .SHIELDS .ACCEL .WEAP T;
CASE (.V/P-OBJ)
22 IS .MINSTREL 24 IS .DEBRIS
OTHERS .V/P
HEAD: .V/P-OBJ ( -- ) T: !INST-SPECIES (.V/P-OBJ) T;
HEAD: .P-OBJ ( -- ) T: .ORBIT .SURF .ATMO .WEATH T;
HEAD: .S-OBJ ( -- ) T: .SPECTRAL .ECOS .STABLE T;

AWK 10/30/85 ) ( Science Officer's Analysis AWK 10/17/85 )
CASE (.ANALYSIS)
32 IS .P-OBJ 23 IS .S-OBJ 25 IS .V/P-OBJ
OTHERS UNRAVEL
: (/ANALYSIS) ( f -- )
CTINIT CTERASE SENSE-ADDR 1.5@ 20UP OR
IF >C+S .OBJECT !INST-CLASS (.ANALYSIS) ICLOSE
TIME DB 4000. D+
BEGIN TIME DB 20VR D> "KEY DR UNTIL ZDRODP
ELSE 20DROP DROP ." I NEED A CURRENT SENSOR READING."
THEN 0. SENSE-ADDR 1.5! ;

( ----------------------Analysis Overlay Suffix-------------------9/10/85)
DISPOSE
CLOSE-OVERLAY
107 OVERLAY ANALYZE-OV
ANALYZE-OV
FORTH DEFINITIONS
: ov/ANALYSIS ( f -- ) ANALYZE-OV ANALYZE-VOC (/ANALYSIS) ;
' ov/ANALYSIS 'ANSYS! \ set forward ref in hyper-ov for
\ system entry
OV-CANCEL