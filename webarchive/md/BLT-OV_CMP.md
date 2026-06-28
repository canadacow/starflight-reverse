0 ( -------- Overlay Prefix for BLT-DV ------------------------------) ( COMBLT - .HYBRID )
1 VOCABULARY BLT-VOC IMMEDIATE
3 78 OPEN-OVERLAY
4 BLT-VOC DEFINITIONS

: HYBRID ( seq -- \ plot a hybrid packed bit at seq; assumes)
    ( xblt, yblt are set)
    DUP BLTSEG ! R 5 ABLT !
    I 2 LCE LBTLT ! I 3 LCE WBTLT !
    R> 4 LCE O DO ABLT @ >R BLTSEG @ >R 4 ABLT +!
        I ' 2+ LCE COLOR ! R> R> ) 3 + LCE
    IF     BLTSEG @ ABLT @ .RUNBIT
    ELSE (BLT)
    THEN
    BLTSEG @ ABLT @ 4 - LE 4 - ABLT +!
LOOP ;

: PIC>PAD ( file# -- ) PAD ADDR>SEG 1+ SWAP FILE< ;

0 ( COMBLT - .RUNBIT )
1 HEX
2 CREATE .RUNBIT ( seg off -- \ given location of run encoded)
3 ( string and XBLT, YBLT, WBTLT, LBTLT and COLOR set, plot BLT)
4 HERE DUP 2- ! FA C, FF C, 36 C, XBLT , 8F C, 06 C, XI ,
5 FF C, 36 C, YBLT , 8F C, 06 C, YI , 5B C, 07 C, 26 C, 88 C,
6 0F C, 06 C, 8F C, 06 C, BLTSEG , 56 C, 57 C, B3 C, C3 C, 02 C,
7 89 C, LE C, X2 , 88 C, 06 C, XBLT , 03 C, 06 C, WBTLT , 89 C,
8 06 C, Y2 , 51 C, 33 C, C9 C, FF C, 36 C, BLTSEG , 07 C, 26 C,
9 BA C, OF C, 43 C, 08 C, C9 C, 74 C, 7C C, BB C, C3 C, 48 C,
10 28 C, 06 C, X2 , 25 C, 01 C, 00 C, 75 C, 52 C, FF C, 36 C,
11 BUF-SEG , 07 C, 88 C, 16 C, YI , DI C, E2 C, 88 C, 06 C, XI ,
12 03 C, 16 C, YTABL , 88 C, FA C, DI C, EB C, BA C, FO C, 00 C,
13 73 C, 02 C, 82 C, OF C, 03 C, 05 C, BB C, FB C, 26 C, BA C,
14 05 C, BA C, 36 C, COLOR , 22 C, F2 C, F6 C, D2 C, 22 C, C2 C,
15 OA C, C6 C, 26 C, 88 C, 05 C, FF C, 06 C, YI , 8D C, 06 C,

0 ( COMBLT - .RUNBIT )
1 HEX
2 XI , 38 C, 06 C, Y2 , 75 C, OC C, FF C, 36 C, XBLT , 8F C,
3 06 C, XI , FF C, OE C, YI , EZ C, 85 C, EB C, IE C, 01 C,
4 OE C, XI , 88 C, 06 C, XI , 38 C, 06 C, Y2 , 78 C, OC C,
5 28 C, 06 C, WBTLT , FF C, OE C, YI , EB C, FO C, EB C, 04 C,
6 89 C, 06 C, XI , 59 C, 49 C, 74 C, 03 C, E9 C, 6D C, FF C,
7 SF C, 5E C, IE C, 07 C, FB C, AD C, BB C, DB C, FF C, 27 C,
8 DECIMAL