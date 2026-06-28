0
1 ( FILES - LOAD/READ ME
2 ( FILES - Directory record field access
3 ( FILES - Directory field definitions
4 ( FILES - INIT-DIR
5 ( FILES - GET# DISK-CODE FILE
6 ( FILES - SPACE ALLOCATION VARIABLES AND CONSTANTS
7 ( FILES - FILE-START/END
8 ( FILES - FILE-START/END
9 ( FILES - O-START/END A-START/END B-START/END
10 ( FILES - INSTALL-FILES
11 ( FILES - DIRECTORY RECORDS 000 - 009
12 ( FILES - DIRECTORY RECORDS 010 - 019
13 ( FILES - DIRECTORY RECORDS 020 - 029
14 ( FILES - DIRECTORY RECORDS 030 - 039
15 ( FILES - DIRECTORY RECORDS 040 - 049
16 ( FILES - DIRECTORY RECORDS 050 - 059
17 ( FILES - DIRECTORY RECORDS 060 - 069
18 ( FILES - DIRECTORY RECORDS 070 - 079
19 ( FILES - DIRECTORY RECORDS 080 - 089
20 ( FILES - DIRECTORY RECORDS 090 - 099
21 ( FILES - DIRECTORY RECORDS 100 - 109
22 ( FILES - DIRECTORY RECORDS 110 - 119
23 ( FILES - DIRECTORY RECORDS 120 - 129
24 ( FILES - DIRECTORY RECORDS 130 - 139
25 ( FILES - BLOCK 26 IS START OF GENERATED DIRECTORY
26 DIRECTORY ..........INSTANCE ..?7*#.IROOT
27 STRING .............APORT-PIC .C. ......PHRASECO
28 LISTICONS .......(.MOVE-DW ....*...ENGINEER
29 ( FILES - BLOCK 28 IS END OF GENERATED DIRECTORY
(FILES - Directory field definitions)
: DFIELD
    (offset <name> -- \ define directory field )
    (At run time: record# <fieldname> -- addr \ in buffer )
CREATE C, ( PFA==\offset )
DOES>
    CE SWAP DOFFBLK BLOCK + SWAP + ;

    0 DFIELD FILE-NAME   (12 ASCII characters)
    12 DFIELD FILE-TYPE   (0=fixd,1=var,2=overlay)
    13 DFIELD FILE-START  (start of file on disk)
    15 DFIELD FILE-END    (end of file on disk)
    17 DFIELD FILE-REC    (max # records)
    19 DFIELD FILE-RLEN   (max record length)
    20 DFIELD FILE-SLEN   (status record length)

(FILES - LOAD/READ ME)
2 2 24 THRU (load file compiler & data)
4 INSTALL-FILES (allocate disk space)
5 23040 28 BLOCK 1008 + !
6 46016 28 BLOCK 1010 + ! (add b signature to directory)
8 SAVE-BUFFERS
10 FORGET DIRBASE

(FILES - Directory record field access)
2 26 C= DIRBASE (base block of directory)
4 DOFFBLK (direc# -- offset blk \ calc directory record#)
    (offset & block)
    DUP 96 < NOT
    IF 96 DIRBASE 2+
    ELSE DUP 48 < NOT
        IF 48 DIRBASE 1+
        ELSE 0 DIRBASE
        THEN
    THEN
>R - 21 * R> ;

(FILES - INIT-DIR)
: INIT-DIR ( -- \ initialize disk file directory)
    140 0 DO I FILE-NAME 12 BL FILL
    I FILE-TYPE 9 0 FILL LOOP ;
    : .RJ ( n -- \ right justify) 0 5 D.R SPACE ;
    : DIR ( start -- \ display directory from start to end)
        CR ." dir#     disk #rec rlen slen"
        ." start end " 140 SWAP
        DO CR ?TERMINAL IF LEAVE THEN
            I .RJ
            I FILE-NAME 12 TYPE
            I FILE-TYPE CE .RJ
            I FILE-REC CE .RJ
            I FILE-RLEN CE .RJ
            I FILE-SLEN CE .RJ
            I FILE-START @ .RJ I FILE-END @ .RJ LOOP ;

(FILES - GET# DISK-CODE FILE)
: GET# ( <number> -- n \ get number from input stream)
    BL WORD NUMBER DROP ;
    CASE DISK-CODE ( c -- n )
        ASCII A IS 1
        ASCII B IS 2
        ASCII X IS 3
        OTHERS 0
    :
    : FILE (file# <name> disk #rec rlen slen -- \)
        (enter a file in the file directory)
        GET# >R BL WORD COUNT I FILE-NAME SWAP CMOVE
        BL WORD COUNT DROP CE DISK-CODE I FILE-TYPE C!
        GET# I FILE-REC ! GET# I FILE-RLEN C!
        GET# I FILE-SLEN C! R> DROP ;
FILES - SPACE ALLOCATION VARIABLES AND CONSTANTS (8-29-85)
ASSUMES 9 SEC/TRK ACCESS)
0 C= INITIAL-DPA (initial freespace pointer for disk a)
323040 C= INITIAL-DPB (initial freespace pointer for disk b)
422848 C= FINAL-DPA (end of freespace on disk a)
545BBB C= FINAL-DPB (end of freespace on disk b)
6 V= DPA (disk a free space pointer)
7 V= DPB (disk b free space pointer)
B : INIT-DPAB ( -- set initial free space pointers)
INITIAL-DPA DPA ! INITIAL-DPB DPB !
FREE-SPACE ( -- display amount of free space on the disks)
FINAL-DPA DPA @ CR ." DISK A = " U ." FREE SEGS"
FINAL-DPB DPB @ CR ." DISK B = " U ." FREE SEGS";
BYTES>BLOCKEND (vsa -- n \ compute number of bytes to end)
( of block)
0 &A U/MOD DROP NEGATE 64 + 16* ;

FILES - O-START/END A-START/END B-START/END (9-09-85)
O-START/END 0 0 ;
A-START/END ( -- start-vsa end-vsa \ allocate space on diska)
DPA @ FILE-START/END
DUP 1+ DUP FINAL-DPA U< NOT IF UNRAVEL THEN DPA ! ;
B-START/END ( -- start-vsa end-vsa \ allocate space on diskb)
DPB @ FILE-START/END
DUP 1+ DUP FINAL-DPB U< NOT IF UNRAVEL THEN DPB ! ;
X-START/END ( -- start-vsa end-vsa \ allocate space on diskb)
( and block align) DBP @ BYTES)BLOCKEND 16/ DUP 64 = NOT
IF DBP + ELSE DROP THEN B-START/END ;
CASE FILE-TYPE (file-type -- start end \ find disk space)
0 IS O-START/END 1 IS A-START/END 2 IS B-START/END
3 IS X-START/END
OTHERS UNRAVEL

FILES - FILE-START/END (3-4-85)
SEGISTBLK ( dp-vsa -- dp-vsa #seglistblk #rlstblk #rec rlen )
( \ given a freespace address and the current file in )
(file#, calc some parameters)
DUP BYTES)BLOCKEND ( do-vsa >eob -- )
FILE # FILE-RLEN CB ( do-vsa >eob rlen -- )
2DUP ( IF )R DROP DUP BLOCKEND 16/ + 1024 R) THEN
>R I / ( do-vsa>eob>r len)
FILE # FILE-REC @ >R I MIN
( do-vsa#recslistblk -- #rec rlen)
>R I J * 16 /MOD SWAP IF I+ THEN
( do-vsa #seglistblk -- #rlstblk #rec rlen)
I I' = NOT IF OVER BYTES)BLOCKEND 16/ MAX THEN
>R R> R>;

FILES - INSTALL-FILES (3-4-85)
INSTALL-FILES ( -- allocate space for files)
INIT-DPAB
140 I DO I 43 = NOT IF I DUP FILE# !
FILE-TYPE DB FILE-CASES
I FILE-END ! I FILE-START !
ELSE 40 FILE-START @ 43 FILE-START !
40 FILE-END @ 43 FILE-END !
THEN
LOOP .FREE-SPACE ;

FILES - FILE-START/END (3-4-85)
FILE-START/END ( dp-vsa -- start-vsa end-vsa \ given a )
( freespace address and the current file in file#, compute)
( the adjusted freespace pointer and the start & end vsas.)
SEGISTBLK ( dp-vsa #seglistblk #rlstblk #rec rlen --)
>R SWAP - ( do-vsa #seglistblk #rec' -- rlen )
1024 I / ( do-vsa #seglistblk #rec' rec/bik -- rlen )
/MOD 64 * ( dp-vsa #seglistblk recrec slbk -- rlen )
SWAP R) * ( dp-vsa #seglistblk slbk #bytes -- )
16 /MOD SWAP IF I+ THEN + ( dp-vsa vsa-len --)
OVER + 1- ;

FILES - DIRECTORY RECORDS 000 - 009 (9-12-85)
INIT-DIR
( dir# name disk #rec rlen slen)
<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>FILE 000</td>
    <td>DIRECTORY</td>
    <td>0</td>
    <td>140</td>
    <td>21</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 001</td>
    <td>INSTANCE</td>
    <td>B</td>
    <td>9408</td>
    <td>16</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 002</td>
    <td>IROOT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 003</td>
    <td>ISYSTEM</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 004</td>
    <td>INACTIVE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 005</td>
    <td>FRAGMENT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 006</td>
    <td>ELO-CPIC</td>
    <td>B</td>
    <td>301</td>
    <td>16</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 007</td>
    <td>JAPPLICATION</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 008</td>
    <td>GAZ-CPIC</td>
    <td>A</td>
    <td>195</td>
    <td>16</td>
    <td>0</td>
  </tr>
  <tr>
    <td>FILE 009</td>
    <td>MEC-CPIC</td>
    <td>A</td>
    <td>178</td>
    <td>16</td>
    <td>0</td>
  </tr>
</table>
<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>4</td>
    <td>FILE 010 BOOT/KERNEL</td>
    <td>A</td>
    <td>8192</td>
    <td>16</td>
    <td>0</td>
  </tr>
  <tr>
    <td>5</td>
    <td>FILE 011 BOX</td>
    <td>B</td>
    <td>64</td>
    <td>16</td>
    <td>8</td>
  </tr>
  <tr>
    <td>6</td>
    <td>FILE 012 STARPORT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>7</td>
    <td>FILE 013 BANK</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>9</td>
  </tr>
  <tr>
    <td>8</td>
    <td>FILE 014 BANK-TRANS</td>
    <td>B</td>
    <td>7</td>
    <td>19</td>
    <td>6</td>
  </tr>
  <tr>
    <td>9</td>
    <td>FILE 015 PERSONNEL</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>FILE 016 CREWMEMBER</td>
    <td>B</td>
    <td>6</td>
    <td>20</td>
    <td>24</td>
  </tr>
  <tr>
    <td>11</td>
    <td>FILE 017 ASSIGN-CREW</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>24</td>
  </tr>
  <tr>
    <td>12</td>
    <td>FILE 018 SHIP-CONFIG</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
  <tr>
    <td>13</td>
    <td>FILE 019 TRADE-DEPOT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>FILE 040 SPECIMEN</td>
    <td>B</td>
    <td>28</td>
    <td>16</td>
    <td>13</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 041 RUIN</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>7</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 042 TVEHICLE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>7</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 043 BIO-DATA</td>
    <td>0</td>
    <td>28</td>
    <td>16</td>
    <td>13</td>
    <td>(use specimen cal)</td>
  </tr>
  <tr>
    <td>FILE 044 TPORT-PIC</td>
    <td>B</td>
    <td>145</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 045 FLUX-NODE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>8</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 046 NEBULA</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>6</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 047 CAPT-LOG</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>36</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 048 STRING</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 049 BPORT-PIC</td>
    <td>B</td>
    <td>153</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>FILE 020 SHIP</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>75</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 021 MVS-CPIC</td>
    <td>A</td>
    <td>379</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 022 TIME</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>4</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 023 STARSYSTEM</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>8</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 024 STAR</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>6</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 025 VESSEL</td>
    <td>B</td>
    <td>25</td>
    <td>65</td>
    <td>16</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 026 ELEMENT</td>
    <td>B</td>
    <td>23</td>
    <td>23</td>
    <td>6</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 027 MESSAGE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>17</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 028 ARTIFACT</td>
    <td>B</td>
    <td>51</td>
    <td>30</td>
    <td>6</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 029 PROJECTILE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>8</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>FILE 050 PHRASECONTRL</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>6</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 051 SUBJECT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 052 ORIGINATOR</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>19</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 053 MESSAGE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>2</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 054 <UNUSED></td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 055 TEXT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>40</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 056 SCROLL-TEXT</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>44</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 057 ANALYZE-TEXT</td>
    <td>B</td>
    <td>15</td>
    <td>190</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 058 BUTTONS</td>
    <td>B</td>
    <td>14</td>
    <td>73</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 059 BLT-HEAD</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>12</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>FILE 030 NOM-CPIC</td>
    <td>A</td>
    <td>71</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 031 SPE-CPIC</td>
    <td>B</td>
    <td>118</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 032 PLANET</td>
    <td>B</td>
    <td>61</td>
    <td>22</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 033 THR-CPIC</td>
    <td>B</td>
    <td>155</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 034 OPERATIONS</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 035 NOTICE</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>1</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 036 EVALUATION</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>25</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 037 VEL-CPIC</td>
    <td>B</td>
    <td>292</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 038 VPR-CPIC</td>
    <td>A</td>
    <td>78</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 039 MIN-CPIC</td>
    <td>A</td>
    <td>131</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rlen</th>
    <th>slen</th>
  </tr>
  <tr>
    <td>FILE 060 <UNUSED></td>
    <td>A</td>
    <td>128</td>
    <td>16</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 061 ENCOUNTER</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>17</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 062 ICON1:1</td>
    <td>B</td>
    <td>50</td>
    <td>18</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 063 ICON1:2</td>
    <td>B</td>
    <td>50</td>
    <td>18</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 064 ICON1:4</td>
    <td>B</td>
    <td>50</td>
    <td>18</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 065 ICON-NAME</td>
    <td>B</td>
    <td>27</td>
    <td>27</td>
    <td>0</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 066 <UNUSED></td>
    <td>B</td>
    <td>0</td>
    <td>0</td>
    <td>16</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 067 REGIONS</td>
    <td>B</td>
    <td>6</td>
    <td>28</td>
    <td>2</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 068 CREATURE</td>
    <td>B</td>
    <td>100</td>
    <td>156</td>
    <td>17</td>
    <td></td>
  </tr>
  <tr>
    <td>FILE 069 ORO:</td>
    <td>0</td>
    <td>0</td>
    <td>0</td>
    <td>1</td>
    <td></td>
  </tr>
</table>
<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rln</th>
    <th>slen</th>
    <th>compressed</th>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rln</th>
    <th>slen</th>
    <th>compressed</th>
  </tr>
  <tr>
    <td>4</td>
    <td>FILE 070 CHKFLIGHT-OV</td>
    <td>B</td>
    <td>65</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 100 ORBIT-OV</td>
    <td>B</td>
    <td>400</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>5</td>
    <td>FILE 071 FRACT-OV</td>
    <td>B</td>
    <td>270</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 101 CAPTAIN</td>
    <td>B</td>
    <td>247</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>6</td>
    <td>FILE 072 ICONP-OV</td>
    <td>B</td>
    <td>50</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 102 SCIENCE</td>
    <td>B</td>
    <td>195</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>7</td>
    <td>FILE 073 SITE-OV</td>
    <td>B</td>
    <td>80</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 103 NAVIGATR</td>
    <td>B</td>
    <td>39</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>8</td>
    <td>FILE 074 HYPERMSG-OV</td>
    <td>B</td>
    <td>100</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 104 SHIPBUTTONS</td>
    <td>B</td>
    <td>200</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>9</td>
    <td>FILE 075 GPOLY</td>
    <td>B</td>
    <td>89</td>
    <td>4</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 105 *MAP-OV</td>
    <td>B</td>
    <td>250</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ] 145+stk</td>
  </tr>
  <tr>
    <td>10</td>
    <td>FILE 076 FACET</td>
    <td>B</td>
    <td>72</td>
    <td>4</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 106 HYPER-OV</td>
    <td>B</td>
    <td>435</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>11</td>
    <td>FILE 077 VERTEX</td>
    <td>B</td>
    <td>134</td>
    <td>3</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 107 ANALYZE-OV</td>
    <td>B</td>
    <td>135</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>12</td>
    <td>FILE 078 BLT-OV</td>
    <td>B</td>
    <td>35</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 108 LAUNCH-OV</td>
    <td>B</td>
    <td>50</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>13</td>
    <td>FILE 079 MISC-OV</td>
    <td>B</td>
    <td>77</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 109 FLUX-EFFECT</td>
    <td>B</td>
    <td>33</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rln</th>
    <th>slen</th>
    <th>compressed</th>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rln</th>
    <th>slen</th>
    <th>compressed</th>
  </tr>
  <tr>
    <td>4</td>
    <td>FILE 080 BANK-OV</td>
    <td>B</td>
    <td>104</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 110 OP-OV</td>
    <td>B</td>
    <td>204</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>5</td>
    <td>FILE 081 ASSCREW-OV</td>
    <td>B</td>
    <td>170</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 111 ITEMS-OV</td>
    <td>B</td>
    <td>354</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>6</td>
    <td>FILE 082 PERSONNEL-OV</td>
    <td>B</td>
    <td>270</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 112 LSYSICON</td>
    <td>B</td>
    <td>47</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>7</td>
    <td>FILE 083 SHIPGRPH-OV</td>
    <td>B</td>
    <td>159</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 113 MSYSICON</td>
    <td>B</td>
    <td>28</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>8</td>
    <td>FILE 084 CONFIG-OV</td>
    <td>B</td>
    <td>189</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 114 SSYSICON</td>
    <td>B</td>
    <td>11</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>9</td>
    <td>FILE 085 TDEPOT-OV</td>
    <td>B</td>
    <td>235</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 115 BEHAV-OV</td>
    <td>B</td>
    <td>360</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>10</td>
    <td>FILE 086 EDIT-OV</td>
    <td>B</td>
    <td>220</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 116 CMAP</td>
    <td>B</td>
    <td>10</td>
    <td>64</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>11</td>
    <td>FILE 087 PORTMENU-OV</td>
    <td>B</td>
    <td>148</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 117 INSTALL</td>
    <td>B</td>
    <td>50</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>12</td>
    <td>FILE 088 VITA-OV</td>
    <td>B</td>
    <td>250</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 118 HEAL-OV</td>
    <td>B</td>
    <td>67</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>13</td>
    <td>FILE 089 HP-OV</td>
    <td>B</td>
    <td>320</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 119 REPAIR-OV</td>
    <td>B</td>
    <td>78</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
</table>

<table>
  <tr>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rln</th>
    <th>slen</th>
    <th>compressed</th>
    <th>dir#</th>
    <th>name</th>
    <th>disk</th>
    <th>#rec</th>
    <th>rln</th>
    <th>slen</th>
    <th>compressed</th>
  </tr>
  <tr>
    <td>4</td>
    <td>FILE 090 LP-OV</td>
    <td>B</td>
    <td>340</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 120 GAME-OV</td>
    <td>B</td>
    <td>313</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>5</td>
    <td>FILE 091 SENT-OV</td>
    <td>B</td>
    <td>299</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 121 PLSET-OV</td>
    <td>B</td>
    <td>150</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>6</td>
    <td>FILE 092 TV-OV</td>
    <td>B</td>
    <td>275</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 122 MAPS-OV</td>
    <td>B</td>
    <td>150</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
  </tr>
  <tr>
    <td>7</td>
    <td>FILE 093 COMM-OV</td>
    <td>B</td>
    <td>425</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 123 VES-BLT</td>
    <td>X</td>
    <td>188</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>8</td>
    <td>FILE 094 COMMSPEC-OV</td>
    <td>B</td>
    <td>140</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 124 STORM-OV</td>
    <td>B</td>
    <td>75</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>9</td>
    <td>FILE 095 SEED-OV</td>
    <td>B</td>
    <td>150</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 125 HUM-PIC</td>
    <td>B</td>
    <td>30</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>10</td>
    <td>FILE 096 LISTICONS</td>
    <td>B</td>
    <td>40</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 126 VEL-PIC</td>
    <td>B</td>
    <td>27</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>11</td>
    <td>FILE 097 MOVE-OV</td>
    <td>B</td>
    <td>237</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
    <td>FILE 127 THR-PIC</td>
    <td>B</td>
    <td>17</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>12</td>
    <td>FILE 098 ENGINEER</td>
    <td>B</td>
    <td>140</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 128 ELO-PIC</td>
    <td>B</td>
    <td>38</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
  <tr>
    <td>13</td>
    <td>FILE 099 DOCTOR</td>
    <td>B</td>
    <td>78</td>
    <td>16</td>
    <td>0</td>
    <td>\[+\]</td>
    <td>FILE 129 AND-PIC</td>
    <td>B</td>
    <td>27</td>
    <td>16</td>
    <td>0</td>
    <td>\[ ]</td>
  </tr>
</table>
0 (FILES - DIRECTORY RECORDS 130 - 139)
1
2 ( dir# name disk #rec rlen slen compressed )
3
4 FILE 130 COMPOUNDS B 23 7 0
5 FILE 131 IT-OV B 103 16 0
6 FILE 132 COMBAT-OV B 400 16 0
7 FILE 133 DAMAGE-OV B 200 16 0
8 FILE 134 <UNUSED> 0 0 0 0
9 FILE 135 <UNUSED> 0 0 0 0
10 FILE 136 <UNUSED> 0 0 0 0
11 FILE 137 <UNUSED> 0 0 0 0
12 FILE 138 <UNUSED> 0 0 0 0
13 FILE 139 <UNUSED> 0 0 0 0
14
15 (END)

10/15/85) STRING ..........BPORT-PIC .c.(....PHRASECONTRL........S
OBJECT ..........ORIGINATOR ..........MESSAGE' ..........<U
USED) ..........TEXT ..........(SCROLL-TEXT ..........ANA
LYTE-TEXT...?..>,BUTTONS .&...IBLT-HEAD ..........<UMU
SED> ..........ENCOUNTER ..........ICON:1:1 ...8.2...ICON1
:2 ...9.q.2...ICON1:4 .r.*.2...ICON-NAME +,Y...,<UNUSE
D> ..........REGIONS .Z.d....CREATURE .e...d...ORD:
..........CHKFLIGHT-OV...T.A...FRAC-T-OV .u.b...ICONP-OV
.....2...SITE-OV ....P...HYPERMSG-OV .e.H.d..EPOLY
....I...Y...FACET ....a.H...VERTEX ..........BLT-OV
......#.MISC-OV ./.C.M...BANK-OV .i.c.h...ASSIGN-OV
.d...PERSONNEL-OV.........SHIPGRAPH-OV ..........CONFIG-OV
:.w...T.DEPOSIT-OV .x.b.k...EDIT-OV .c.)...PORTMENU-OV .
?..R...VITA-OV .S.L.z...HP-OV .M..e...LP-OV .
'.T..SENT-OV .a.+...TV-OV ..........COMM-OV ...
6)...COMMSPEC-OV .H.S....SEED-OV .T.i....
27

0 (FILES - BLOCK 26 IS START OF GENERATED DIRECTORY
1
2
3
4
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

3-1-85) LISTICONS .j...(...MOVE-OV ...^...ENGINEER .......D
CTOR ...X.N...ORBIT-OV .Y.h...CAPTAIN .i. w..SC
IENCE :.'*C...NAVIGATOR .#1!'...SHIPBUTTONS J!.'H.#MA
P-OV ...#z...HYPER-OV .#>X3...ANALYZE-OV .?ZEX...LAUN
CH-OV .FWKZ...FLUX-EFFECT .x.k...OP-OV ..&dBL...ITEMS
-OV .eFk(b...LSYSICON .6iu/...MSYSICON .vl.(...SYSVIC
ON .(.f...(...BEHAV-OV ..(.h...CMAP ..$,.t...INSTALL
.-+*2...HEAL-OV .s.*C...REPAIR-OV ."o@N...GAME-OV
.p+(.9...PLSET-OV .),)...MAPS-OV .?T...VES-BLT
.-+*...STORM-OV .<...K...HUM-PIC ...$...VEL-PIC
.T.?...THR-PIC .B.P...ELO-PIC .G.v.&...AND-PIC
.w./...COMPOUNDS .//...IT-OV ..//g...COMBAT-OV
../1...DAMAGE-OV .!1(H...<UNUSED> ..........<UNUSED>
........(UNUSED) ..........(UNUSED) ..........(UNUSED)
........(UNUSED) ...........
28

0 DIRECTORY ..........INSTANCE ..Z?*e$..IROOT ..........I (FILES - BLOCK 28 IS END OF GENERATED DIRECTORY 3-1-85)
1 SYSTEM ..........INACTIVE ..........FRAGMENT ..........EL
2 O-CPIC .8*-...APPLICATION.......GAZ-CPIC ...B.C...MEC
3 -CPIC .C.t.2...BOOT/KERNEL .u.t!...BOX ...8...STAR
4 PORT ..........BANK ..........BANK-TRANS .-.5....PERSO
5 NNEL ..........CREWMEMBER .6=...ASSIGN-CREW ..........SHIP-C
6 ONFIG ..........TRADE-DEPOT ..........SHIP ..........KMY5-CPI
7 C .u.t!...TIME ..........STARSYSTEM ..........STAR
8 ..........VESSEL .6...(A.ELEMENT )J.J....MESSAGE
9 ..........ARTIFACT .K.+J...PROJECTILE ..........NON-CPIC
10 .p*68...SPE-CPIC ...!v...PLANET .-v.=...THR-CPIC
11 .w...OPERATIONS ..........NOTICE ..........EVALUATION
12 ..........VEL-CPIC ...5.$...VPR-CPIC .7#.N...MIN-CPIC .
13 .#.$...SPECIMEN .6.0...RUIN ..........TVEHICLE ..
14 ..........BIO-DATA .6.0...TPORT-PIC .R.b...FLUX-NODE ...
15 ..........NEBULA ..........CAPT-LOG ..........$
29