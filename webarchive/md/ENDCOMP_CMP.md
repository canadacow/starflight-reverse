0 (ENDCOMP - system initialization 8-27-85)
1 #SHIP >C+S   (position ship at starport)
2 1000 INST-X ! 792 INST-Y ! FLUSH ICLOSE
3 1000 XABS ! 792 YABS !
4
5 ?REPAIR OFF   (turn off request for repair)
6 FTRIG OFF     (clr trigger-pressed flag)
7 STAR-HR OFF   (set star-hr to midnight)
8 O. LAST-UPDATE D!
9 STARGATE OFF  (set date to day 1)
10 PORTDATE OFF
11 10000. REAL-MS/STAR-HR D!
12 3 MONITOR !   (**** testing only ****)
13 STORM OFF 100 XEFF !
14 CR ." TYPE: NODRIVES DOS CLRFBC SYSGEN STARFLIT.COM BYE"