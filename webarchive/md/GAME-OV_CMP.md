0 ( GAME-OV ------ OVERLAY PREFIX ----------------------
1 ( GAME OPTIONS - CONSTANTS
2 ( GAME OPTIONS - VARIABLES
3 ( GAME OPTIONS - VARIABLES
4 ( GAME OPTIONS - 'S #CPL #LPS
5 ( GAME OPTIONS - ?BL<-
6 ( GAME OPTIONS - ##LINES
7 ( GAME OPTIONS - #YBLT #YBLT .SUB$
8 ( GAME OPTIONS - ,LINES
9 ( GAME OPTIONS - .FORMAT BORDERMARGINS
10
11
12 ( GAME OPTIONS - ERASEWIND ERASELINE .PAGE
13 ( GAME OPTIONS - BORDER
14 ( GAME OPTIONS - PRESSANY .GAMEOPS
15 ( GAME OPTIONS - .LOADGAME .SAVEGAME
16
17 ( GAME OPTIONS - .ERROR1 BLINK
18 ( GAME OPTIONS - ?GAMESDK !TIMESTAMP TIME>DISK
19 ( GAME OPTIONS - .INSERTSAVE REMOVEGAME
20 ( GAME OPTIONS - .ERROR2 LOADSAVE
21 ( GAME OPTIONS - .INSERTLOAD
22 ( GAME OPTIONS - .CKSUMERROR SAVECHK
23 ( GAME OPTIONS - LOADGAME
24 ( GAME OPTIONS - .INSERTGAME
25 ( GAME OPTIONS - .KEYTORESUME
26 ( GAME OPTIONS - PRESERVEDISPLAY RESTOREDISPLAY
27 ( GAME OPTIONS - ESCODISABLE ESCENABLE OFFCACHE ONC
28 ( GAME OPTIONS - CHECKSUM
29
30 ( GAME OPTIONS - .LOADING .LOADED
31 ( GAME OPTIONS - .SAVING DONE
32 ( GAME OPTIONS - PRMSAV PRMLDD
33 ( GAME OPTIONS - RETSAV RETSAV
34 ( GAME OPTIONS - .RS testing words
35 ( GAME OPTIONS - !DISK
36 ( GAME OPTIONS - <DISK >DISK
37 ( GAME OPTIONS - ARR>DISK DISK>ARR
38 ( GAME OPTIONS - DSP>DISK DISK>DSP
39 ( GAME OPTIONS - DISK>KRN KRN>DISK
40 ( GAME OPTIONS - RTN>DISK DISK>RTN PRM>DISK
41 ( GAME OPTIONS - DATASAVE
42 ( GAME OPTIONS - SETSAVE CLRSAVE
43 ( GAME OPTIONS - DATALOAD
44 ( GAME OPTIONS - LOADGAME
45 ( GAME OPTIONS - SAVEGAME
46 ( GAME OPTIONS - .CONFIGHEAD MONITORTYPE
47 ( GAME OPTIONS - MEMORYSIZE
48 ( GAME OPTIONS - CONFIGAME
49
50 ( SAVEGAME - GET-OPTION#
51 ( SAVEGAME - GAMEOPCASES RESUMEGAME
52 ( GAME OPTIONS - >GAMEOPTIONS
53 ( GAME OPTIONS - GAMEOPTIONS
54 ( GAME OPTIONS - <GAMEOPTIONS
55 ( GAME OPTIONS - GAMEOPS

55 ( GAME OPTIONS - GAMEOPS
56
57 ( GAME-OV ------ OVERLAY SUFFIX ----------------------
0 ( GAME-OV ------ OVERLAY PREFIX ---------------------- 7-11-85) ( GAME OPTIONS - VARIABLES 9-26-85)
1 V: LMARG   ( left margin )
2 VOCABULARY GAME IMMEDIATE
3 120 OPEN-OVERLAY
4 GAME DEFINITIONS
5
6 2500 TRANS-ALLOT (allot space for heads)
7
8 NEWT-DF
9
10
11
12
13
14
15

( GAME OPTIONS - VARIABLES 9-26-85)
V: LMARG   ( left margin )
V: RMARG   ( right margin )
V: TMARG   ( top margin )
V: BMARG   ( bottom margin )
V: CHARHEIGHT   ( height of character )
V: CHARWIDTH   ( width of character )
V: LINESPACING   ( pixels between lines )
V: CPL   ( characters/line )
V: LPS   ( lines/screen )
V: #ADDR   ( string address )
V: #LEN   ( length of string )
V: #LINES   ( number of lines string occupies )
V: SUB#ADDR   ( substring address )
V: SUB#LEN   ( substring length )

0 ( GAME OPTIONS - CONSTANTS 9-26-85) ( GAME OPTIONS - '!' #CPL #LPS 9-26-85)
1 0 C: KRNBLK   ( base block for kernal image )
2 64 C: DSPBLK   ( base block for display image )
3 80 C: RTNBLK   ( base block for return stack image )
4 81 C: PRMBLK   ( base block for parameter stack )
5 82 C: ARRBLK   ( base block for array data )
6 4 C: RDROP   ( # bytes to drop from the return stack )
7 0 C: SORDROP   ( # bytes to drop from the parm stack )
8 Back up 5.
9 YALT, XALT,XORMODE) XALT, WALT, ALT, STSCa
10 COLOR T COLOR.

HEAD: !$ ( addr cnt -- \ set current string )
T: #LEN ! #ADDR ! T;

HEAD: #CPL ( -- \ compute characters/line )
T: RMARG @ LMARG @ - CHARWIDTH @ / CPL ! T;

HEAD: #LPS ( -- \ compute lines/screen )
T: TMARG @ BMARG @ - CHARHEIGHT @ LINESPACING @ + / LPS ! T;

0 ( GAME OPTIONS - VARIABLES 9-26-85) ( GAME OPTIONS - ?BL<- 9-26-85)
1 \ V: ESC-EN   ( ESC key enable flag )
2 \ V: ESC-PFA   ( pfa of current escape invoked routine )
3 \ V: #CACHE   ( # of cache buffers possible )
4 V: [BCACHE]   ( start of cache space address )
5 V: RESUME   ( resume play flag )
6 V: TIMESTAMP   ( save version identifier )
7 V: RTNTEMP 80 ALLOT ( temp return stack space )
8 V: NSYSK   ( new memory size in k bytes )
9 V: CKSUM   ( check sum accumulator )
10 V: TYPE-BAK   ( type vector backup )
11 V: EMIT-BAK   ( emit vector backup )
12 V: BURST-BAK   ( display buffer seg backup )
13 V: BUFCNT-BAK   ( " count " )
14 V: YTAB-BAK   ( " " ytab " " )
15

HEAD: ?BL<- ( addr -- addr' \ given address, end if space else )
T: ( decrement until a blank space is encountered )
BEGIN
    DUP C@ BL = NOT
WHILE
    1-
REPEAT T;
0 ( GAME OPTIONS - #LINES
1
2 HEAD: #LINES ( -- \ compute number of lines will be occupied)
3 T: ( by the current string)
4 $ADDR @ SUB$ADDR !
5 1 #LINES ! ( count initialized)
6 BEGIN
7 SUB$ADDR @ CPL @ + DUP
8 $ADDR @ $LEN @ + UC
9 WHILE
10 ?BLK- ( address.of.linebreak.blank --)
11 1+ SUB$ADDR !
12 1 #LINES !
13 REPEAT DROP T;
14

0 ( GAME OPTIONS - #YBLT #XBLT .SUB$
1
2 HEAD: #YBLT ( -- \ compute initial line location for current )
3 T: ( text message so that the message is centered)
4 #LINES
5 LPS @ #LINES @ - / CHARHEIGHT @ LINESPACING @ * NEGATE
6 TMARG @ + YBLT ! T;

8 HEAD: #XBLT ( -- \ compute x location for current substring)
9 T: ( such that the current substring is centered)
10 YBLT @ 900 YBLT ! 0 XBLT ! SUB$ADDR @ SUB$LEN @ TYPE
11 YBLT ! RMARG @ LMARG @ + 2/
12 XBLT @ 2/ NEGATE + XBLT ! T;
13
14 HEAD: .SUB$ ( -- \ plot centered substring)
15 T: #XBLT SUB$ADDR @ SUB$LEN @ TYPE T;

0 ( GAME OPTIONS - .#LINES
1 HEAD: .#LINES ( -- \ plot current string as center formated)
2 T: #YBLT
3 $ADDR @ SUB$ADDR !
4 BEGIN
5 SUB$ADDR @ CPL @ + DUP
6 $ADDR @ $LEN @ + UC
7 WHILE
8 ?BLK- ( address.of.linebreak.blank --)
9 SUB$ADDR @ -
10 SUB$LEN : .SUB$
11 CHARHEIGHT @ LINESPACING @ * NEGATE YBLT +!
12 SUB$LEN @ 1+ SUB$ADDR +!
13 REPEAT DROP
14 $ADDR @ $LEN @ + SUB$ADDR @ - SUB$LEN ! .SUB$ T;
15
0 ( GAME OPTIONS - ERASEWIND ERASELINE .PAGE
1
2 HEAD: ERASEWIND ( -- \ erase text in display window)
3 T: COLOR @ 150 20 40 140 BLACK POLY-WINDOW-FILL 'COLOR T;
4
5 HEAD: ERASELINE ( -- \ erase text below display window)
6 T: COLOR @ 17 20 5 159 BLACK POLY-WINDOW-FILL 'COLOR T;
7
8 HEAD: .PAGE
9 T: BORDERMARGINS ERASEWIND >2FONT .FORMAT T;
10
11
12
13
14
15

0 ( GAME OPTIONS - .LOADGAME .SAVEGAME
9-26-85)
HEAD: .LOADGAME ( -- \ display load game disk message)
T: >3FONT S3 17I POS ." STARFLIGHT"
" PLEASE INSERT A COPY OF THE GAME DISK INTO DRIVE A."
.PAGE PRESSANY T;

HEAD: .SAVEHEAD ( -- \ display save game header message)
T: >3FONT S3 17I POS ." SAVE" 10 XBLT +! ." GAME" >OFONT T;

HEAD: .LOADHEAD ( -- \ display load game header message)
T: >3FONT S3 17I POS ." LOAD" 10 XBLT +! ." GAME" >OFONT T;

0 ( GAME OPTIONS - BORDER
9-26-85)
2 HEAD: BORDER ( -- \ display standard interface border with )
3 T: ( Interstel logo)
4 WHITE 'COLOR
5 5 155 10 160 LLINE 10 160 150 180 LLINE
6 150 160 155 155 LLINE 155 155 155 25 LLINE
7 155 25 150 20 LLINE 150 20 20 20 LLINE
8 20 20 17 23 LLINE 17 23 17 30 LLINE
9 17 50 14 33 LLINE 14 33 8 33 LLINE
10 8 33 5 36 LLINE 5 36 5 155 LLINE
11 5 29 COLOR @ .ILOGO T;
12
13
14
15

0 ( GAME OPTIONS - PRESSANY .GAMEOPS
9-26-85)
2 HEAD: PRESSANY ( -- \ display message below border)
3 T: >2FONT 20 17 POS. ERASELINE
4 ." PRESS ANY KEY TO CONTINUE" >OFONT KEY DROP T;
5
6 HEAD: .GAMEOPS ( -- \ display message below border)
7 T: >DISPLAY DARK BORDER
8 >3FONT 46 17I POS ." GAME" 10 XBLT +! ." OPTIONS"
9 >2FONT 39 17 POS ." SELECT AN OPTION"
10 34 120 POS ." 1. SAVE GAME"
11 34 100 POS ." 2. RESUME GAME"
12 34 80 POS ." 3. CONFIGURE SYSTEM" >OFONT T;
13
14
15

0 ( GAME OPTIONS - .ERROR1 BLINK
9-26-85)
HEAD: .ERROR1 ( -- \ display load game disk message)
T: " PLEASE REMOVE THE GAME DISK." .PAGE T;

HEAD: BLINK ( pfa n -- \ blink blue to white n times)
T: 0 DO BLUE !COLOR DUP EXECUTE
WHITE 'COLOR DUP EXECUTE LOOP DROP T;
0 (GAME OPTIONS - ?GAMEDSK !TIMESTAMP TME>DISK 9-26-85)
1
2 HEAD: ?TIMEDISK ( -- t \ does loaded disk match timestamp?)
3 T: EMPTY-BUFFERS 359 BLOCK 1012 + @ TIMESTAMP @ = T;
4
5 HEAD: ?GAMEDSK ( -- t \ is the current game disk loaded?)
6 T: ?TIMEDISK
7 359 BLOCK 1008 + @ 23040 = AND T;
8 HEAD: !TIMESTAMP
9 T: ( -- \ take the lo word of the real time clock)
10 (and store it into the variable TIMESTAMP; 0 not allowed)
11 TIME 2+ @ ?DUP 0= IF 2 THEN TIMESTAMP ! T;
12
13 HEAD: TME>DISK ( -- \ write the timestamp to the disk)
14 T: ( NOTE: virgin play disk has 0 in timestamp field)
15 TIMESTAMP @ 359 BLOCK 1012 + ! SAVE-BUFFERS T;

0 (GAME OPTIONS - .INSERTLOAD 9-26-85)
1
2 HEAD: .INSERTLOAD ( -- \ display load save disk message) T:
" PLEASE REMOVE THE GAME DISK AND INSERT THE SAVE DISK INTO DRIVE A." .PAGE T;
HEAD: REMOVEGAME2 ( -- \ make sure game disk is removed)
T: BEGIN
?GAMEDSK ( check for removal of game disk)
WHILE
BEEP '.INSERTLOAD I BLINK ( if game disk still in, beep)
PRESSANY
REPEAT T;
HEAD: INSERTLOAD ( -- \ insert the save disk for loading)
T: .INSERTLOAD PRESSANY
REMOVEGAME2 ( check for removal of game disk)
LOADSAVE T; ( check for matching save disk)

0 (GAME OPTIONS - .INSERTSAVE REMOVEGAME 9-26-85)
1
2 HEAD: .INSERTBLANK ( -- \ display remove game disk message) T:
" PLEASE REMOVE THE GAME DISK AND INSERT A BLANK FORMATTED DISK FOR DATA STORAGE INTO DRIVE A." .PAGE T;
6 HEAD: REMOVEGAME ( -- \ make sure game disk is removed)
7 T: BEGIN
?GAMEDSK ( check for removal of game disk)
WHILE
BEEP '.INSERTBLANK I BLINK ( if game disk still in, beep)
PRESSANY
REPEAT T;
14 HEAD: INSERTBLANK ( -- \ insert a blank disk for game storage)
15 T: .INSERTBLANK PRESSANY REMOVEGAME T;

0 (GAME OPTIONS - .CKSUMERROR SAVECHK 9-26-85)
HEAD: .CKSUMERROR ( -- \ warn user of checksum error)
T: ERASELINE BEEP
" SAVE DISK CONTAINS BAD DATA. PREPARE TO EXIT." .PAGE
PRESSANY PAGE BYE T;
HEAD: SAVECHK ( -- \ warn user game not saved)
T: 359 BLOCK 1016 + @ NOT
IF ERASELINE BEEP
" GAME IN PROGRESS NOT SAVED. PREPARE TO EXIT".PAGE
PRESSANY PAGE BYE
THEN T;

0 (GAME OPTIONS - .ERROR2 LOADSAVE 9-26-85)
2 HEAD: .ERROR2 ( -- \ feedback if correct save disk not loaded)
3 T: " INSERT THE CORRECT SAVE DISK INTO DRIVE A." .PAGE T;
HEAD: LOADSAVE ( -- \ make sure right save disk is loaded)
T: BEGIN
?TIMEDISK NOT ( check for matching save disk)
WHILE
BEEP '.ERROR2 I BLINK ( if save disk not in, beep)
PRESSANY
REPEAT T;

0 (GAME OPTIONS - .ERROR3 LOADGAME 9-26-85)
HEAD: .ERROR3 ( -- \ display re-load game disk message)
T: " RE-INSERT THE GAME DISK INTO DRIVE A." .PAGE T;
HEAD: LOADGAMEDSK ( -- \ make sure game disk is loaded)
T: BEGIN
?GAMEDSK NOT ( check for removal of game disk)
WHILE
BEEP '.ERROR3 I BLINK ( if game disk not in, beep)
KEY DROP
REPEAT T;
0 ( GAME OPTIONS - .INSERTGAME
2 HEAD: .INSERTGAME ( -- \ display load game disk message) T;
3 " PLEASE REMOVE THE SAVE DISK AND RE-INSERT THE GAME DISK INTO T; ( -- \ turn off escape key path to game options)
4 DRIVE A." .PAGE
5 PRESSANY
6 LOADGAMEDSK T; ( check for game disk reload)
7
8
9
10
11
12
13
14
15

( GAME OPTIONS - ESCDISABLE ESCENABLE OFFCACHE ONCACHE 9-26-85)
HEAD: ESCDISABLE
HEAD: ESCENABLE
T: ( -- \ turn on escape key path to game options)
ESC-EN ON T;

( install number of cache blocks in variable [#cache] during)
( configure-system)
HEAD: OFFCACHE ( -- \ turn cache memory off)
T: #CACHE OFF CACHE-BEGIN DUP @ [BCACHE] ! OFF CACHE-HEAD OFF T;

HEAD: ONCACHE ( -- \ turn cache memory back on)
T: [#CACHE] @ #CACHE ! AUTO-CACHE EMPTY-CACHE T;

0 ( GAME OPTIONS - .KEYTORESUME
2 HEAD: .KEYTORESUME ( -- \ display press key to resume message)
3 T: " PLEASE PRESS ANY KEY TO RESUME THE GAME IN PROGRESS."
4 .PAGE PRESSANY T;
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

( GAME OPTIONS - CHECKSUM
HEAD: CHECKSUM ( addr count -- \ accum a check sum given)
T: ( memory start and byte count)
0 DO DUP I + C@ CKSUM +! I /LOOP DROP T;

0 ( GAME OPTIONS - PRESERVEDISPLAY RESTOREDISPLAY
2 HEAD: PRESERVEDISPLAY ( preserve current display)
3 T: DBUF-SEG @ 0 [BCACHE] @ 0 16394 LCMOVE T;
4
5 HEAD: RESTOREDISPLAY ( move picture from cache to display)
6 T: [BCACHE] @ 0 DBUF-SEG @ 0 16394 LCMOVE T;
7
8
9
10
11
12
13
14
15
0 ( GAME OPTIONS - .LOADING .LOADED
1
2 HEAD: .LOADING ( -- \ display message to user)
3 T: ERASELINE
4 " LOADING GAME..." .PAGE
5 55 17 POS ." PLEASE WAIT" >OFONT T;
6
7 HEAD: .LOADED
8 T: ( -- \ game save complete, wait for key then exit)
9 ERASELINE
10 "...GAME LOAD COMPLETE." .PAGE
11 PRESSANY T;
12
13
14
15

0 ( GAME OPTIONS - .SAVING DONE
1
2 HEAD: .SAVING ( -- \ display message to user)
3 T: ERASELINE
4 " SAVING GAME..." .PAGE
5 55 17 POS ." PLEASE WAIT" >OFONT T;
6
7 HEAD: DONE ( -- \ game save complete, wait for key then exit)
8 T: ERASELINE
9 * GAME SAVE COMPLETE. REMOVE THE SAVE DISK AND PREPARE TO EXIT
10 ".PAGE
11 PRESSANY DARK BYE T; ( exit to system)
12
13
14
15

0 ( GAME OPTIONS - PRMSAV PRMLOD
1 CREATE PRMSAV ( addr -- \ save parm stack image at addr)
2 ( with the parameter stack pointer in the format:)
3 { [sp][----------1000 bytes----------][sp0] }
4 HERE DUP 2- ! HEX SB C, B9 C, 27 C, 43 C, 43 C, 56 C, 57 C,
5 BB C, FB C, BB C, 36 C, SPO , 81 C, EE C, EB C, 03 C, B9 C,
6 EB C, 03 C, F3 C, A4 C, SF C, SE C, AD C, BB C, DB C, FF C,
7 27 C,
8 CREATE PRMLOD ( addr -- \ given addr of parm stack image)
9 ( move it to the stack area and load the parm stack pointer)
10 HERE DUP 2- ! SB C, BB C, 27 C, 43 C, 43 C, B9 C, 76 C, FE C,
11 B9 C, 7E C, FC C, BB C, F3 C, FA C, IE C, 07 C,
12 BB C, 3E C, SPO , BI C, EF C,
13 EB C, 03 C, B9 C, EB C, 03 C, F3 C, A4 C, 03 C, 26 C , 'RDROP ,
14 BB C, 76 C, FE C, BB C, 7E C, FC C, FB C, AD C, BB C, DB C,
15 FF C, 27 C, DECIMAL

9-26-85) ( GAME OPTIONS - RETSAV RETSAV
HEX
CREATE RETSAV ( addr -- \ save return stack image at addr)
( with the current return stack pointer in the format:)
{ [rpl]----------80 bytes----------}[r0] HERE DUP 2- !
SB C, B9 C, 2F C, 43 C, 43 C, 56 C, 57 C, BB C, FB C, BB C,
36 C, RO , 83 C, EE C, 50 C, B9 C, 50 C, 00 C, F3 C, A4 C,
SF C, 5E C, AD C, BB C, DB C, FF C, 27 C,
CREATE RETJMP ( addr -- \ given addr of return stack image)
( move it to the return stack and jump to next word)
HERE DUP 2- ! FA C, IE C, 07 C,
SB C, BB C, 2F C, 43 C, 43 C, BB C, F3 C, 57 C, BB C, 3E C,
RO , 83 C, EF C, 50 C, B9 C, 50 C, 00 C, F3 C, A4 C, 5F C,
03 C, 2E C , 'RDROP , BB C, 76 C, 00 C, 45 C, 45 C, FB C,
AD C, BB C, DB C, FF C, 27 C,
DECIMAL

9-26-85) ( GAME OPTIONS - .RS testing words
exit
V= RBASE
V= RO'
V= RP'
: .RS ( addr -- \ dump return stack image names at addr)
DUP RBASE !
DUP 82 + RO' !
RO @ SWAP B - RO' @ SWAP - RP' !
BEGIN
RP' @ RO' @ = NOT
WHILE
RP' @ @ 2 RP' +!
2- @+ NFA CR ID.
REPEAT ;

9-26-85) ( GAME OPTIONS - !DISK
HEAD: !DISK ( mem-seg mem-offset base-blk #bytes tf -- \ )
T: ( move data to/from memory to disk, tf=1-->disk )
>R DUP 0 1024 U/MOD ( mseg moff blk #b rem blks -- tf)
SWAP IF 1+ THEN ( mseg moff blk #b blks' -- tf)
?DUP IF 0 DO
4 PICK I 64 * + 4 PICK
0DS 5 PICK I + BLOCK 2OVER 2OVER
J NOT IF 2SWAP THEN
9 PICK 1024 UNIM LCMOVE
J IF UPDATE THEN
5 PICK 1024 UNIM CHECKSUM
DROP 2DROP 1024 -
LOOP
I IF SAVE-BUFFERS THEN
THEN R> DROP 2DROP 2DROP T;
0 ( GAME OPTIONS - <DISK>DISK
1
2 HEAD: <DISK
3 T: ( mem-seg mem-offset base-blk #bytes -- \ move data)
4 ( from disk to memory)
5 0 !DISK T;
6
7 HEAD: >DISK
8 T: ( mem-seg mem-offset base-blk #bytes -- \ move data)
9 ( from memory to disk)
10 1 !DISK T;

HEAD: DISK>KRN ( -- \ move kernal thru OVA from save disk)
T: @DS 1800 KRNBLK DVA @ 1800 - <DISK T;

HEAD: KRN>DISK ( -- \ move kernal thru OVA to save disk)
T: @DS 1800 KRNBLK DVA @ 1800 ->DISK T;

0 ( GAME OPTIONS - ARR>DISK DISK>ARR
1
2 HEAD: ARR>DISK ( -- \ move array image to save disk)
3 T: LFSEG @ 0 ARRBLK
4 SYSK @ 64 + 1- LFSEG @ -16* ( seg off blk #bytes --)
5 >DISK T;
6
7 HEAD: DISK>ARR ( -- \ load array image from save disk)
8 T: LFSEG @ 0 ARRBLK
9 SYSK @ 64 + 1- LFSEG @ -16* ( seg off blk #bytes --)
<DISK T;

HEAD: RTN>DISK ( -- \ save return stack to disk)
T: RTNBULK BLOCK RETSAV UPDATE SAVE-BUFFERS T;

HEAD: DISK>RTN
T: ( -- \ get return stack from disk and move it to)
( return stack temp array)
RTNBULK BLOCK RTNTEMP B2 CMOVE T;

HEAD: PRM>DISK ( -- \ save parm stack to disk)
T: PRMBLK BLOCK PRMSAV UPDATE SAVE-BUFFERS T;

HEAD: DISK>PRM ( -- \ get parm stack from disk)
T: PRMBLK BLOCK PRMLOD T;

0 ( GAME OPTIONS - DSP>DISK DISK>DSP
1
2 HEAD: DSP>DISK ( -- \ move display image from temporary )
3 T: ( location in cache to save disk)
4 [BCACHE] @ 0 DSPBLK 16 1024 * >DISK T;
5
6 HEAD: DISK>DSP ( -- \ move display image from save disk to )
T: ( temporary location in cache)
9 [BCACHE] @ 0 DSPBLK 16 1024 * <DISK T;
10
11
12
13
14
15

HEAD: DATASAVE ( -- \ save game image data to disk)
T: .SAVING ( give user message)
CKSUM OFF ( initialize checksum)
TME>DISK ( timestamp to disk)
KRN>DISK ( save kernal thru oval)
DSP>DISK ( save display image)
ARR>DISK ( save data arrays to disk)
PRM>DISK ( save parameter stack to disk)
RTN>DISK ( save return stack to disk)
CKSUM @ 359 BLOCK 1014 + ! ( save checksum)
0 359 BLOCK 1008 + ! ( clear signature)
UPDATE SAVE-BUFFERS T;
0 ( GAME OPTIONS - SETSAVE CLRSAVE )
1
2 HEAD: SETSAVE ( -- \ set game-saved flag)
3 T: 359 BLOCK 1016 + ON FLUSH T;
4
5 HEAD: CLRSAVE ( -- \ clear game-saved flag)
6 T: 359 BLOCK 1016 + OFF T;
7
8
9
10
11
12
13
14
15

0 ( GAME OPTIONS - DATALOAD )
1
2 HEAD: DATALOAD ( -- \ load game image data to memory)
3 T: .LOADING ( give user message)
4 CKSUM OFF ( initialize checksum)
5 EMPTY-BUFFERS
6 DISK>KN ( load kernel thru oval)
7 DISK>DSP ( load display image)
8 DISK>ARR ( load data arrays)
9 DISK>PRM ( load parameter stack)
10 DISK>RTN ( load return stack to RTNTEMP)
11 CKSUM @ 359 BLOCK 1014 + @ = ( cmp check sum)
12 IF .LOADED
13 ELSE .CKSUMERROR
14 THEN T;
15

0 ( GAME OPTIONS - LOADGAME )
1
2 LOADGAME ( -- \ load game state from save disk assumes game)
3 ( disk is loaded)
4 >DISPLAY DARK BORDER ( draw border & logo)
5 .LOADHEAD ( draw heading)
6 EMPTY-BUFFERS OFFCACHE
7 359 BLOCK 1012 + @ TIMESTAMP ! ( restore time id#)
8 SAVECHK ( check if saved)
9 INSERTLOAD ( load save disk)
10 DATALOAD ( load data from disk)
11 .INSERTGAME CLRSAVE ( insert the game disk)
12 TIMESTAMP ON THE>DISK ( mark disk in play)
13 .KEYTOSAVE SET CURRENT ( "press key to resume")
14 RESUME ON
15 RINTEMP RETJMP; ( continue where saved)

9-26-85) ( GAME OPTIONS - SAVEGAME )
HEAD: SAVEGAME ( -- \ save current game state)
T: >DISPLAY DARK
BORDER ( draw border & logo)
.SAVEHEAD ( draw heading)
SETSAVE ( set game saved flag)
INSERTBLANK ( load blank disk for storage)
DATASAVE ( save data to disk)
DONE T; ( exit to system)

9-26-85) ( GAME OPTIONS - .CONFIGHEAD MONITORTYPE )
HEAD: .CONFIGHEAD ( -- \ display configure game header message)
T: >FONT 34 171 POS.
." CONFIGURE" 10 XBLT +! ." SYSTEM" >OFONT T;

HEAD: MONITORTYPE ( -- \ display monitor type message and get)
T: ( user choice)
>2FONT ERASEWND ERASELINE
37 17 POS. ." SELECT MONITOR TYPE"
40 120 POS. ." 1. BLACK,WHITE"
40 100 POS. ." 2. RGB"
40 80 POS. ." 3. COLOR TV OR"
38 70 POS. ." COMPOSITE"
BEGIN 'KEY ASCII I ASCII 4 WITHIN UNTIL
LKEY @ ASCII 0 - MONITOR ! )LORES T;

9-26-85) ( GAME OPTIONS - MEMORIESIZE )
HEAD: MEMORIESIZE
T: ( -- \ display memory size options, get user )
( choice and set memory up)
>2FONT ERASEWND ERASELINE
39 17 POS. ." SELECT MEMORY SIZE"
27 120 POS. ." 1. 128 K   6. 448 K"
27 108 POS. ." 2. 192 K   7. 512 K"
27 96 POS. ." 3. 256 K   8. 576 K"
27 84 POS. ." 4. 320 K   9. 640 K"
27 72 POS. ." 5. 384 K "
BEGIN 'KEY ASCII I ASCII 4 WITHIN UNTIL
LKEY @ ASCII 1 - 64 * 127 + NSYSK ! T;
0 | GAME OPTIONS - CONFIGAME

2 : CONFIGAME ( -- \ configure game system params)
3 >DISPLAY DARK BORDER ( draw border & logo)
4 .CONFIGHEAD ( draw heading)
5 MONITORTYPE ( select monitor type)
6 MEMORIESIZE ( select memory size)
7 NSYSK @ SYSK @ = NOT TIMESTAMP @ NOT OR
8 ( configure if last time or mem size change)
9 IF TIMESTAMP @ IF INSERTBLANK ARR>DISK THEN
10 NSYSK @ SYSK ! CONFIGURE-SYSTEM
11 TIMESTAMP @ IF DISK>ARR ,INSERTGAME THEN
12 THEN
13 TIMESTAMP @ NOT IF TIMESTAMP ON TME>DISK THEN ;

( SAVEGAME - GAMEOPCASES RESUMEGAME )
HEAD: RESUMEGAME ( -- \ resume game in progress)
T: RESUME ON T;
CASE GAMEOPCASES ( n -- \ execute game option chosen)
ASCII 1 IS SAVEGAME
ASCII 2 IS RESUMEGAME
ASCII 3 IS CONFIGAME
OTHERS UNRAVEL

( GAME OPTIONS - )GAMEOPTIONS

HEAD: >GAMEOPTIONS
T: ( -- \ do set up for game options procedure)
ESCDISABLE ( turn off esc key path)
!TIMESTAMP ( mark time)
TME>DISK ( mark play disk)
FLUSH ( save virtual data)
OFFCACHE ( turn cache memory off)
SAVE-OVERLAY ( preserve current display)
PRESERVEDISPLAY ( in cache mem area) T;

0 | SAVEGAME - GET-OPTION#

2 HEAD: GET-OPTION# ( -- c \ get user menu choice ascii 1-3)
3 T: BEGIN
4 'KEY
5 ASCII 1 ASCII 4 WITHIN
6 UNTIL LKEY @ T;

( GAME OPTIONS - GAMEOPTIONS )

HEAD: GAMEOPTIONS ( -- \ do game options procedure)
T: RESUME OFF ( clear resume flag)
BEGIN
.GAMEOPS ( display game option menu)
GET-OPTION#
GAMEOPCASES ( get user choice)
RESUME @ ( execute choice)
UNTIL T;
0 ( GAME OPTIONS - <GAMEOPTIONS
1 .
2 HEAD: <GAMEOPTIONS
3 T; ( -- \ do clean up for game options procedure)
4 RESTOREDISPLAY ( move picture from cache to display)
5 ONCACHE ( turn cache memory on)
6 SET-CURRENT ( make current instance memory resident)
7 ESCENABLE T; ( turn on escape path)
8 .
9 .
10 .
11 .
12 .
13 .
14 .
15 .

9-26-85) ( GAME-OV ------ OVERLAY SUFFIX ---------------------- 9-26-85)
TIMESTAMP OFF ( initialize game Play flag)
DISPOSE
CLOSE-OVERLAY
120 OVERLAY GAME-OV
GAME-OV
FORTH DEFINITIONS
: LOADGAME ( -- ) GAME-OV GAME LOADGAME ;
: CONFIGAME ( -- ) GAME-OV GAME CONFIGAME ;
: GAMEOPS ( -- ) GAME-OV GAME GAMEOPS ;

: GAMEOPM ' GAMEOPS MODULE ;
OV-CANCEL
' GAMEOPM ESC-PFA ! ( patch esc key link)
ESC-EN ON ( turn on path to game save)
359 BLOCK 1012 + OFF ( initialize game play flag)

0 ( GAME OPTIONS - GAMEOPS
1 .
2 : GAMEOPS ( -- \ top level game option word)
3 >GAMEOPTIONS
4 GAMEOPTIONS
5 <GAMEOPTIONS ;
6 .
7 .
8 .
9 .
10 .
11 .
12 .
13 .
14 .
15 .