0 ( ------------------Overlay prefix for BUTTONS--------
1 ( 'Flight Button tasking
2 ( 'Flight Button tasking
3 ( 'Flight Button tasking A
4 ( 'Flight Button tasking A
5 ( 'Flight Button tasking A
6 ( 'Flight Button tasking A
7 ( 'Flight Button Key Cases SCIENCE OFFICER A
8 ( 'Flight Button Key Cases CAPTAIN A
9 ( 'Flight Button Key Cases CAPTAIN A
10 ( 'Flight Button Key Cases CAPTAIN A
11 ( 'Flight Button Key Cases CAPTAIN A
12 ( 'Flight Button Key Cases SCIENCE OFFICER A
13 ( 'Flight Button Key Cases SCIENCE OFFICER A
14 ( 'Flight Button Key Cases NAVIGATOR A
15 ( 'Flight Button Key Cases ENGINEER A
16 ( 'Flight Button Key Cases COMM OFFICER A
17 ( 'Flight Button Key Cases DOCTOR A
18 ( 'Flight Button Key Cases A
19 ( 'Flight Button Key Cases A
20 ( 'Flight Button Key Cases A
21 ( 'Flight Button Key Cases A
22 ( ------------------Overlay Suffix for BUTTONS--------
0 ( ----------------------Overlay prefix for BUTTONS---------------------- )
1
2 VOCABULARY BTN-VOC IMMEDIATE
3 104 OPEN-OVERLAY
4 BTN-VOC DEFINITIONS
5
6 V= DISEMBARK
7 V= 'AUX \ 0 = NOP 1 = STATUS 2 = SENSORS 3 = DAMAGE
8 \ 4 = MERCATOR

('Flight Button tasking')
AWK 12/21/84
EXIT
: XEQ-BUTTON ( n -- ) 'BUTTON @ EXECUTE ;
V= BTN-REC#
: .ABTN ( menu# btn# -- )
>SR 58 FILE# ! RECORD# ! 93 119 I 11 * - POS. >2FONT
vBLT @ 93 OVER 7 - 156 BLACK POLY-WINDOW-FILL
WHITE !COLOR IBTN RX) 12 * + 12 TYPE SET-CURRENT ;

: .BTN-TEXT ( menu# -- )
58 FILE# ! DUP RECORD# ! BTN-REC# !
BLACK ERASE-BUTTONS 93 119 POS. >2FONT WHITE !COLOR
*BTN CB 12 * 0 DO IBTN I + 12 TYPE NEXT-BUTTON 12 +LOOP
SET-CURRENT ;

('Flight Button tasking')
AWK 1/05/85
EXIT
: NEW-BUTTON ( n -- )
SB FILE# ! BTN-REC# @ RECORD# !
THIS-BUTTON @ SWAP - DUP O @BTN CO WITHIN
IF BLUE OVER BLACK THIS-BUTTON @ .HIGHLIGHT .HIGHLIGHT
THIS-BUTTON ! ELSE DROP THEN SET-CURRENT ;

('Flight Button tasking')
AWK 1/12/85
EXIT
: BTN-CLEANER ( -- )
V) 'BUTTON ! \ restore button function table addr
V) DUP THIS-BUTTON ! \ restore button that called this task
V) DUP BTN-REC! \ restore button menu species
CLR-BUTTONS \ clear old button highlights
CTERASE DISEMBARK è 0=
IF .BTN-TEXT BLUE SWAP .HIGHLIGHT \ restore button graphics
ELSE DROP THEN ; \ or not

: BTN-INITTER ( addr n -- )
BTN-REC# @ >V \ push button menu species
THIS-BUTTON @ >V \ push calling button
'BUTTON @ >V \ push button function table
.BTN-TEXT INIT-BUTTON \ execute new button graphics
'BUTTON ; \ store button function table addr
0 ('Flight Button tasking')
2 : (BTN) (--) THIS-BUTTON @ .ON ;
3 :>BTN BLUE (BTN) ;
4 : BTN> BLACK (BTN) ;
5
6 : BTN-KEY-CASE (--)
7 : (KYSSCAN) DROP ?DUP
8 IF NEW-BUTTON THEN ?TRIG
9 IF :BTN THIS-BUTTON @ XEQ-BUTTON THEN :
10
11 \ scans keypad for a dY and moves button-highlight accordingly
12 \ if trigger has been pressed, the current button is executed
13 \ if DISSEMBARK has been set, exit the starship
14
0 ('Flight Button Key Cases SCIENCE OFFICER')
2 CASE (GET-AUX)
3 1 IS /STATUS 2 IS GET-SENSORS 3 IS /DAMAGE \ 4 IS .MERC
4 OTHERS NOP
5
6 : GET-CONSOLE (--)
7 SHIP-CONSOLE BLACK ERASE-VS 'AUX e (GET-AUX)
8 BTN-REC# @ ,BTN-TEXT BLUE THIS-BUTTON @ .HIGHLIGHT ;

0 ('Flight Button Key Cases CAPTAIN')
2 : 1.10BTN (--)
3 'AUX @ A = 0= IF .MERC THEN ' (GETSITE) MODULE BTN> ;
4 : 1.11BTN (--)
5 1 'AUX !
6 'ov>DESCEND MODULE ' DESCEND MODULE BTN> NOT ;
7
8 CASE 1.1BTN,XEQ
9 0 IS 1.10BTN 1 IS 1.11BTN 2 IS NOT
10 OTHERS BTN>
11
12 : SF-RESTORE
13 DEPTH SWAP -1 ;?DUP IF 0 DO DROP LOOP THEN ;
14

('Flight Button Key Cases CAPTAIN')
: >PORT (--) NOT >R NOT R> ;
: >PLANET (--)
PAD 300 + SCAN !
CTINIT CTERASE ." WAIT...SCANNING PLANET." PLHI @ 0=
IF ' BIO MODULE THEN DEPTH-R> ' TV MODULE R@ EP-RESTORE
DISSEMBARK OFF GET-CONSOLE ;
: >SPACE (--)
CTINIT CTERASE ." CAPTAIN, WE CAN'T DISSEMBARK IN SPACE!"
2500 MS CTERASE DISSEMBARK OFF ;
CASE >DISSEMBARK
5 IS >PORT 0 IS >PLANET
OTHERS >SPACE

('Flight Button Key Cases CAPTAIN')
: 10BTN (--)
/LAUNCH/LAND
IF ' BTN-CLEANER ' BTN-KEY-CASE
' L.BTN,XEQ 7 ' BTN-INITER DOTASKS THEN BTN> 1 O .ABTN ;
: 11BTN (--)
DISSEMBARK ON BTN> CONTEXT-ID# @ >DISSEMBARK ;
: 12BTN (--) /ITEMS BTN> ;
: 13BTN (--) /LOG-PLAN BTN> ;
: 14BTN (--) /CAPT-LOG BTN> ;

CASE 1BTN,XEQ
0 IS 10BTN 1 IS 11BTN 2 IS 12BTN
3 IS 13BTN 4 IS 14BTN 5 IS NOT
OTHERS BTN>
0 ('Flight Button Key Cases' SCIENCE OFFICER AWK 12/21/84) (
    'Flight Button Key Cases' ENGINEER AWK 12/21/84 )
    2 : 20BTN (--) /STATUS BTN;
    3 : 21BTN (--) /SENSORS BTN;
    4 : 22BTN (--) BEEP BTN;
    5
    6 CASE 2BTN.XEQ
        0 IS 20BTN   1 IS 21BTN   2 IS 22BTN   3 IS NOT OTHERS BTN>
    7 OTHERS NOP

0 ('Flight Button Key Cases' SCIENCE OFFICER AWK 12/21/84) (
    'Flight Button Key Cases' COMM OFFICER AWK 12/21/84 )
    EXIT
    : 50BTN (--) BTN;
    : 51BTN (--) BEEP BTN;
    : 52BTN (--) BEEP BTN;
    6
    7 CASE 5BTN.XEQ
        0 IS 50BTN   1 IS 51BTN   2 IS 52BTN   3 IS NOT OTHERS BTN>

0 ('Flight Button Key Cases' NAVIGATOR AWK 1/05/84) (
    'Flight Button Key Cases' DOCTOR AWK 12/21/84 )
    2 : 30BTN (--) /(UD)SHIELD 3 0 .ABTN BTN;
    3 : 31BTN (--) /(DIS)ARM 3 1 .ABTN BTN;
    4 : 32BTN (--) MANEUVER MODULE BTN;
    5 : 33BTN (--)
    6 /FTL/SUB BTN>
    7 IF 'JUMP'FTL MODULE THEN :
    8 : 34BTN (--) /STARMAP GET-CONSOLE ;
    9
    10 CASE 3BTN.XEQ
        0 IS 30BTN   1 IS 31BTN   2 IS 32BTN   3 IS 33BTN   4 IS 34BTN   5 IS NOT OTHERS BTN>
0 ( 'Flight Button Key Cases
AWK 12/21/84 ) ( 'Flight Button Key Cases
AWK 12/21/84 )
: SHIP-BTNS
' BTN-CLEANER ' BTN-KEY-CASE ' OBTN.XEQ 0 ' BTN-INITER DOTASKS DISEMBARK OFF :

0 ( 'Flight Button Key Cases
AWK 12/21/84 ) ( -------------------Overlay Suffix for BUTTONS-------------------)
CLOSE-OVERLAY
104 OVERLAY BTN-DV
: ovFLIGHT
PLHI OFF SHIP-CONSOLE
BTN-DV BTN-VOC DISEMBARK OFF /STATUS SHIP-BTNS :
OV-CANCEL

0 ( 'Flight Button Key Cases
AWK 12/21/84 )
CASE OBTN.XEQ
0 IS 00BTN 1 IS 01BTN 2 IS 02BTN
3 IS 03BTN 4 IS 04BTN 5 IS 05BTN
OTHERS BTN>