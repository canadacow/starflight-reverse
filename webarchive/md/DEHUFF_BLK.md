( Huffman Decoder: HUFF )
11/06/85 AWK )
: HUFF ( addr cnt -- )
BTOFFSET OFF D4-OFF OFF HB$-PTR OFF 128 HBIT !
'DVECTOR-INIT EXECUTE
BEGIN DUP D4-OFF @ >
WHILE
BEGIN OVER HB$-PTR B + C@ BRANCH-OR-OUT UNTIL
REPEAT ZOROP 'DVECTOR-FINAL EXECUTE ;

\ translate Huffman compressed string into uncompressed string
\ process each character through 'DVECTOR' to send to display,
\ string address, etc.

(Huffman Decoder: variables)
11/06/85 AWK )
AWK 11/06/85)
V= BTADDR \ branch table address
V= BTOFFSET \ offset from BTADDR
V= HB$-PTR \ pointer to current byte in HB$
V= D4-OFF \ offset of current char in D$
V= HBIT \ current bit of HB$ + HB$-PTR
DROP C= 'DVECTOR' \ pfa of display vector
NOP C= 'DVECTOR-INIT' \ pfa of display vector initializer
NOP C= 'DVECTOR-FINAL' \ pfa of display vector final
THERE PAD 288 + ;
\ B)PAD ( b -- ) THERE DUP C@ + ! C! I THERE +! ;
\ B)PAD 'DVECTOR' !
OPAD ( -- ) THERE OFF ;
OPAD 'DVECTOR-INIT' !

(Huffman Decode Vectors)
OHUFFSPACE ( -- ) LSCAN OFF ;
OHUFFSPACE 'DVECTOR-INIT' !
B)HUFFSPACE ( b -- )
LSCAN DUP C@ + ! C! I LSCAN +! ;
B)HUFFSPACE 'DVECTOR' !
CNT)LSCAN ( { n -- n } )
PHRASE# I+ C@ LSCAN C! ;
'CNT)LSCAN 'DVECTOR-FINAL' !

(Huffman Decoder: DELTA-PTRS BRANCH-OR-OUT)
3/29/85 AWK )
DELTA-PTRS ( -- )
DUP @ DUP 128 = HB$-PTR +! 2/ DUP 0= 128 * + HBIT ! ;
BRANCH-OR-OUT ( b -- f )
HBIT C@ AND 0>
BTADDR @ + BTOFFSET @ + C@ DUP 128 AND
IF 127 AND 2* BTOFFSET +!
ELSE I D4-OFF +! 'DVECTOR EXECUTE BTOFFSET OFF THEN
DELTA-PTRS HBIT @ 128 =
\ execute 'DVECTOR' if cell is a char else branch to new cell