0 ( COMBLT - VARIABLES
1 ( COMBLT - ?COLORS HFRAMELEN
2 ( COMBLT - BLTFRAME
3 ( COMBLT - PACKHYBRID
4 ( COMBLT - >TIB
5 ( COMBLT - SAVEFILE GETSLIDE
6 ( COMBLT - >RUNBIT
7 ( COMBLT - >RUNBIT
8 ( COMBLT - .RUNBIT
9 ( COMBLT - .RUNBIT
10 ( COMBLT - .HYBRID
11 ( COMBLT - measure length of communication blts
12 ( COMBLT - measure length of communication blts
0 ( COMBLT - VARIABLES )
1 EMPTY CR ." NOTICE! EMPTY EXECUTED IN COMBLT.CMP "
2 V= #FRAMES
3 V= FRAMEOFF ( frame offset pointer )
4 ( V= LFRAME )
5 V= BIT-COUNT
6 CREATE FILENAME 15 ALLOT
7 2V= DPVA ( allocation pointer within VESBLT )
8 23040 C= INITIAL-DBP ( start vsa of b disk )
9 CREATE BLTCOLORS 16 ALLOT ( flags showing color exists in blt)

0 ( COMBLT - ?COLORS HFRAMELEN )
1
2 : ?COLORS ( -- \ set blt color flags based on contents of blt )
3 BLTCOLORS 16 @ FILL
4 LBLT @ 0 DO
5 WBLT @ 0 DO YBLT @ J - XBLT @ I + LPIXEL
6 BLTCOLORS + ! SWAP C!
7 LOOP LOOP ;

10 : HFRAMELEN ( -- \ compute the length of a hybrid bit frame )
11 [ [frameilen][color][image/run][image] ]
12 LBLT @ WBLT @ * 15 + 16/ 2* 4 + LFRAME ! ;

0 ( COMBLT - BLTFRAME )
1 : BLTFRAME ( -- \ build a blt image for the current color )
2 ( relative to bltseg & frameoff )
3 BIT-COUNT OFF FRAMEOFF @ DUP XR 4 + ABLT ! BLTSEG @ >R
4 LFRAME @ I ' L! COLOR @ I ' 2+ LC! O R> J+ LC!
5 0
6 LBLT @ 0 DO
7 WBLT @ 0 DO YBLT @ J - XBLT @ I + LPIXEL
8 COLOR @ 15 AND = SHL-BIT 1 BIT-COUNT +!
9 BIT-COUNT @ 16 =
10 IF BLTSEG @ ABLT @ L! 2 ABLT !+ 0. BIT-COUNT !
11 THEN
12 LOOP LOOP
13 BIT-COUNT @ ?DUP IF 16 SWAP DO 2* LOOP BLTSEG @ ABLT @ L!
14 ELSE DROP THEN ;

0 ( COMBLT - PACKHYBRID )
9-12-85) ( xblt volt lbit wbit seg -- \ make packed blt )
( data record at seg using hybrid packing )
BLTSEG ! WBLT ! LBLT ! YBLT ! XBLT !
>DISPLAY #FRAMES OFF HFRAMELEN 5 FRAMEOFF ! ?COLORS
16 I DO I 16* I + COLOR ! 1 BLTCOLORS + C8
IF BLTFRAME LFRAME @ 4 - >R 1 #FRAMES +!
BLTSEG @ FRAMEOFF @ 4 + #DS PAD I LCMOVE
PAD PAD I + )RUNBIT PAD I + e2+ I <
IF #DS PAD I + DUP @ 2+ >R BLTSEG @ FRAMEOFF @ 4 + I LCMOVE
I 4 + BLTSEG @ FRAMEOFF @ L! ( adjust framelen )
I BLTSEG @ FRAMEOFF @ 3+ LC! R> A) DROP >R
THEN R> 4 + FRAMEOFF !+ THEN LOOP BLTSEG @ >R
FRAMEOFF @ I 0 L! LBLT @ I 2 LC! WBLT @ I 3 LC!
#FRAMES @ R> 4 LC! ;

0 ( COMBLT - >TIB )
9-12-85) ( addr count -- \ move the string referred to by the )
( stack to the terminal input buffer and append a null )
>IN OFF ZDUP TIB @ SWAP CMOVE
TIB @ + 0 SWAP ! DROP ;

0 ( COMBLT - SAVEFILE GETSLIDE )
9-12-85) ( savefile ( -- \ save current dos file name )
FILENAME 15 BL FILL
FILENAME
8 0 DO I DOS NAM + C@ DUP BL =
IF DROP LEAVE ELSE OVER C! 1+ THEN LOOP
ASCII . OVER C! 1+
3 0 DO I DOS TYP + C@ DUP BL =
IF DROP LEAVE ELSE OVER C! 1+ THEN LOOP DROP ;

: GETSLIDE ( addr count -- \ get slide in file referred to by )
( the stack, send it to the display buffer and reopen the )
( current file )
>IN >R BLK @ >R SAVEFILE >LORES >DISPLAY
>TIB BLK OFF USING 0 BLKBUFFER
FILENAME 15 >TIB USING R2 BLK ! R> >IN ! ;
0 (COMBLT - )RUNBIT
1 HEX
2 CODE >RUNBIT ( source dest len -- \ bit wise run length )
3 ( encoder using word size fetching; BLT compatible)
4 I POP I SHL I SHL I SHL O POP 2 POP W PUSH I PUSH R PUSH
5 O PUSH O INC O INC O W MOV 2 I MOV 100 # 2 MOV U U XOR
6 R R XOR BEGIN U U OR B O= IF LOOS 10 # U MOV
7 THEN U HI U HI XOR B O= RCL U HI RCL B FE C, CB C,
8 U HI 2 HI CMP B
9 O= IF FE C, C2 C, ELSE 2 W ) MOV B W INC R INC 2 HI 2 HI OR B
10 O= IF FE C, C6 C, ELSE FE C, CE C, THEN I # B 2 MOV THEN
11 FF #B 2 CMP O= IF 2 W ) MOV B W INC R INC 2 2 XOR B
12 2 HI 2 HI OR B O= IF FE C, C6 C, ELSE FE C, CE C, THEN THEN
13 LOOP 2 W ) MOV B R INC W POP RW ) MOV R POP I POP
14 W POP NEXT
15 DECIMAL

( COMBLT - .RUNBIT )
HEX
X1 , 3B C, 06 C, Y2 , 75 C, OC C, FF C, 36 C, YBLT , BF C,
06 C, X1 , FF C, OE C, Y1 , EZ C, 85 C, EB C, 1E C, 01 C,
OE C, X1 , BB C, 06 C, X1 , JB C, 06 C, Y2 , 78 C, OC C,
28 C, 06 C, WBLT , FF C, DE C, Y1 , EB C, FO C, EB C, 04 C,
89 C, 06 C, X1 , 59 C, 49 C, 74 C, 03 C, E9 C, 6D C, FF C,
5F C, SE C, 1E C, 07 C, FA C, AD C, BB C, DB C, FF C, 27 C,
DECIMAL

0 (COMBLT - )RUNBIT
1 HEX
2 CREATE >RUNBIT ( source dest len -- \ bit wise run length )
3 ( encoder using word size fetching; BLT compatible)
4 HERE DUP 2- ! 59 C, D1 C, E1 C, D1 C, E1 C, D1 C, E1 C,
5 58 C, SA C, 57 C, 56 C, 55 C, 50 C, 40 C, 40 C, BB C, FB C,
6 8B C, F2 C, BA C, 00 C, 01 C, J3 C, DB C, 33 C, ED C, OA C,
7 DB C, 75 C, 04 C, AD C, BB C, 10 C, 00 C, 32 C, FF C, D1 C,
8 00 C, DD C, D7 C, FE C, CB C, 3A C, FT C, 75 C, 04 C, FE C,
9 CZ C, EB C, 10 C, 88 C, 15 C, 47 C, 45 C, OA C, F6 C, 75 C,
10 04 C, FE C, C6 C, EB C, 02 C, FE C, CE C, B2 C, 01 C, 80 C,
11 FA C, FF C, 75 C, 10 C, 88 C, 15 C, 47 C, 45 C, 32 C, D2 C,
12 0A C, F6 C, 75 C, 04 C, FE C, C6 C, EB C, 02 C, FE C, CE C,
13 EZ C, C1 C, 88 C, 15 C, 45 C, SF C, 89 C, 20 C, 5D C, SE C,
14 SF C, AD C, 88 C, 08 C, FF C, 27 C,
15 DECIMAL

( COMBLT - .HYBRID )
.HEYRIBD ( seg -- \ plot a hybrid packed blt at seg; assumes )
( xbit, vbit are set)
DUP BLTSEG ) R 5 ABLT !
I 2 LCB LBTL ! I 3 LCB WBLT !
R> 4 LCe 0 DO ABLT @ R BLTSEG @ > R 4 ABLT +!
I '2+ LCB COLOR ! R) R> 3 + LCe
IF BLTSEG @ ABLT @ .RUNBIT
ELSE (BLT)
THEN
BLTSEG @ ABLT @ 4 - LE 4 - ABLT +!
LOOP ;

0 (COMBLT - .RUNBIT )
1 HEX
2 CREATE .RUNBIT ( seg off -- \ given location of run encoded)
3 ( string and YBLT, YBLT, WBLT, LBTL and COLOR set, plot BLT)
4 HERE DUP 2- ! FA C, FF C, 36 C, YBLT , BF C, 06 C, X1 ,
5 FF C, 36 C, YBLT , BF C, 06 C, Y1 , 58 C, 07 C, 26 C, BB C,
6 OF C, 06 C, BF C, 06 C, BLTSEG , 56 C, 57 C, 83 C, C3 C, 02 C,
7 89 C, LE C, K2 , BB C, 06 C, YBLT , 03 C, 06 C, WBLT , 89 C,
8 06 C, Y2 , 51 C, J3 C, CF C, FF C, 36 C, BLTSEG , 07 C, 26 C,
9 8A C, OF C, 43 C, 08 C, CF C, 74 C, 7C C, BB C, CS C, 46 C,
10 2B C, 06 C, X2 , 25 C, 01 C, 00 C, 75 C, 52 C, FF C, 36 C,
11 BUF-SEG , 07 C, 88 C, 16 C, Y1 , DI C, E2 C, BB C, 06 C, X1 ,
12 03 C, 16 C, YTBL , BB C, FA C, DI C, EB C, BA C, FO C, 00 C,
13 73 C, 02 C, B2 C, OF C, 03 C, 05 C, 88 C, FB C, 26 C, BA C,
14 05 C, 8A C, J6 C, COLOR , 22 C, F2 C, F6 C, D2 C, 22 C, C2 C,
15 04 C, C6 C, 26 C, BB C, 05 C, FF C, 06 C, X1 , BB C, 06 C,

( COMBLT - measure length of communication blts )
EXIT
: LENRUN ( x y l w addr cnt -- \ )
( given file name string compress )
( ship blt and display length of compress string)
>TIB USING >LORES >DISPLAY 0 BLK>BUFFER
HBUFF-SEG @ PACKHYBRID DARK
HBUFF-SEG @ .HYBRID KEY DROP ;
>ALPHA HBUFF-SEG @ 0 LE U. KEY DROP ;
test 0 99 100 160 " STARPORT.PIC" LENRUN
0 199 100 160 " STARPORT.PIC" LENRUN
4 191 120 72 " ELOWAN.PIC" lenrun
4 191 120 72 " SPEMIN.PIC" lenrun
4 191 120 72 " THRYWL.PIC" lenrun
4 191 120 72 " VELOX.PIC" lenrun ;
0 ( COMBLT - measure length of communication bits 9-10-85)
i exit
2 : test
3    2 194 120 72 " MYSTER.PIC" lenrun
4    4 191 120 72 " GAZURT.PIC" lenrun
5    4 191 120 72 " MECHAN.PIC" lenrun
6    4 191 120 72 " NOMAD.PIC" lenrun
7    4 191 120 72 " VPROBE.PIC" lenrun
8    4 191 120 72 " MINSTREL.PIC" lenrun ;
9
10
11
12
13
14
15

0 ( COMBLT - CMPBLT3 9-12-85)
1
2 : CMPBLT3 ( dir# x y l w addr cnt -- \ given file name string)
3 ( compress communications image and save on disk)
4 >TIB USING >LORES >DISPLAY O BLK>BUFFER
5 HBUF-SEG @ PACKHYBRID DARK
6 HBUF-SEG @ .HYBRID HBUF-SEG @ SWAP >FILE >ALPHA ;
7
8    6 4 191 120 72 " ELOWAN.PIC" CMPBLT3
9    31 4 191 120 72 " SPEMIN.PIC" CMPBLT3
10   33 4 191 120 72 " THRYNN.PIC" CMPBLT3
11   37 4 191 120 72 " VELOX.PIC" CMPBLT3
12   44 0 159 100 160 " STARPORT.PIC" CMPBLT3
13   49 0 99 100 160 " STARPORT.PIC" CMPBLT3
14
15 FORGET #FRAMES