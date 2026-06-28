0 \ OVERLAY PREFIX: SETTING CLASS/ORDER AFIELDS
1 \ constants
2 \ phrased getter/debugger
3 \ start of phrase to iaddr retrieval
4 \ localized search
5 \ scanning word for finding a particular phrase
6 \ actual s" word compiles double literal instance
7
8 \ find a phrase,species,ord object
9 \ find a phrase,species,ord object
10 \ test species of a phrase for singular or plural
11 \ RANDOM NUMBER GENERATOR FROM STARTING FORTH
12
13
14 \ PERCENTAGE ARRAYS FOR COMPUTING EXISTENCE OF LIF
15 \ attribute fields for planets
16 \ orders fields
17 \ continue orders
18 \ whichguy force current CREATURE attribute file
19 \ PROBABILITY ARRAY : CURRENTLY ONE OF A KIND
20 \ store an offset into prob array header
21 ( CASE STATEMENT BY CHARLES EAKER )
22 ( RESULT FROM ACCESSING PROBABILITY ARRAY
23 \ maybe and =chance for probability arrays
24 \ start of context object
25 \ "shape table"
26 \ probs for animal class surfacing
27 \ classes shaping routine
28 \ continue classes epiderm
29 \ generate CLASS_PARMS
30 \ probs arrays for animal orders ground appendages
31 \ textures for surfaces
32 \ continue surface textures
33 \ continue surface textures
34 \ continue (patch) surface textures
35 \ finish surface textures
36 \ weapon feature probability array
37 \ decorative feature probability array
38 \ #of... legs
39 \ movement mode for beings with legs
40 \ orders sizing and setting class fields
41 \ color selection forall plants orders
42 \ color selection forall plants orders
43 \ select weapon
44 \ animate #of legs
45 \ flying generation
46 \ continue setting flying orders
47 \ plant mobility
48 \ continue with plants/animals
49 \ choose animals orders ground appendage (and plan
50 \ choosing ground movement mode
51 \ setting ground movement mode
52 \ animate #of legs
53 \ finish surface textures
54 \ copying order information: stack, retrieve and d
55 \ copying minimal information: regions and niches

55 \ copying minimal information: regions and niches
56 \ OVERLAY SUFFIX: SETTING CLASS/ORDER AFIELDS
57 \ BIO module caller
0 \ OVERLAY PREFIX: SETTING CLASS/ORDER AFIELDS
1 vocabulary hiparms immediate
2
3 89 open-overlay
4 hiparms definitions
5
6 2250 trans-allot
7 newt-dp
8
9
10
11
12
13
14
15

rfq14jun85) \ start of phrase to iaddr retrieval
transient
2v= found

: scan" \ parse to " --- addr,count
ascii " word count 2dup >uppercase ;

: ?match
0 dup found 1.5!
dup phr-cnt cê =
if Cl found 1.5! phrase phr-cnt cê 0 do
    3 pick i + cê over i + cê -
    if 0 DUP found 1.5! leave then loop drop
then ;

0 \ constants
1 decimal
2
3 32 c: planet
4 24 c: star
5 67 c: regions
6 68 c: creature
7 regions iheadien 2 ifield: crowding
8
9
10
11
12
13
14
15

rfq14jun85) \ localized search
\ still uses ?first exit test, so doesn't wrap
2v= (Starting)

: defaultStart
file# ê record# ê r>r
present ci (starting) 1.5! cdrop iclose
r> r> record# ! file# ! ;
defaultStart
: startAt
box-iaddr 1.5ê )c (starting) 1.5ê )c+s ;

0 \ phrased getter/debugger
1
2 head: difind t: 2dup ifind t;
3
4 transient
5 : PRESENT
6 BOX-IADDR 1.5ê )c+s IOPEN ;
7 resident
8
9
10
11
12
13
14
15

\ scanning word for finding a particular phrase
\ follow s" with the phrase object to be found
: (s") 0 dup found 1.5!
record# ê r> file# ê r>
' nop 'map ' inext 'travers ' ' ?>first '?exit !
startat scan"
begin ?match inext ?first found 1.5ê or or until
found 1.5ê - 0=
if ." Phrase " type ," not found" abort then
2drop cdrop iclose found 1.5ê
r> file# ! r> record# ! ;

\ leaves Instance address on top of stack; use )c+s!!
0 \ actual s' word compiles double literal instance addresses
1
2 : s" (s") [compile] 2literal ; immediate
3 : start" [compile] s" (starting) 1.5! ;
4 resident

\ find a phrase,species,ord object
defaultstart
27 iaddr-array ?color
s" red" 1.5, s" red" 1.5,
s" maroon" 1.5, s" rust-colored" 1.5,
s" pink" 1.5, s" reddish orange" 1.5, s" brown" 1.5,
s" beige" 1.5, s" copper-colored" 1.5, s" orange" 1.5,
s" yellowish orange" 1.5, s" yellow" 1.5, s" lemon yellow" 1.5,
s" yellowish green" 1.5, s" brownish green" 1.5, s" green" 1.5,
s" lime green" 1.5, s" blue-green" 1.5, s" turquoise" 1.5,
s" blue" 1.5, s" lavender" 1.5, s" violet" 1.5,
s" purple" 1.5, s" white" 1.5, s" grey" 1.5, s" black" 1.5,
s" very blue" 1.5,

\ test species of a phrase for singular or plural
head: ?s \ phrase object# --- object#.tflag if plural only
t: rput >r >r \ save the creature file,record
2dup >c+s phr-cnt c@ 1-
phrase + c@ ascii S = \ check last letter of ph
inst-species 4 = or \ plural only ?
iclose r> r> rget t; \ restore creature

head: ?. t: rput >r >r 2dup >c+s \ test for 'no dtra'
inst-species 5 = iclose r> r> rget t;

head: .? t: rput >r >r 2dup >c+s \ test for singular
inst-species 3 = iclose r> r> rget t;
\ above two, same para. format as ?s

(RANDOM NUMBER GENERATOR FROM STARTING FORTH 12/23/83)
DECIMAL

head: random t: 0 256 rrnd t;
head: COIN t: 0 2 rrnd t;
head: RANDZ t: 1 100 rrnd t;
head: constrain \ lo,hi,value --- value clipped within lo,hi
t: min max t;

head: scale t: >r i+ over - r> 256 #/ + t;
head: slipper t: crandom (slipper) t;
head: slip! t: begin slipper until scale t;
\ attribute fields for planets

planet 4 1 afield: plan-life
planet 19 1 afield: atmo.density
planet 20 3 afield: narrowest
planet 21 2 afield: flattest
planet 22 2 afield: plan-mass

\ orders fields

creature 0 2 afield: cllo \ lo record# for this class
creature 2 2 afield: clhi \ hi record#
creature 4 3 afield: shape \ token
creature 7 3 afield: exterior \ token
\ creature 10 1 afield region \ record# in REGIONS file
creature 11 1 afield: size.index
creature 12 1 afield: niche
creature 13 3 afield: reddest
creature 16 3 afield: bluest
creature 19 3 afield: texture
creature 22 3 afield: w.append
creature 25 1 afield: w#
creature 26 3 afield: d.append
creature 29 1 afield: d#

\ continue orders

creature 30 3 afield: a.append
creature 33 1 afield: a#
creature 34 3 afield: g.append
creature 37 1 afield: g#
creature 38 3 afield: g.mobility
creature 41 3 afield: a.mobility
creature 44 2 afield: orlo \ lo record# for an order
creature 46 2 afield: orhi \ hi record#

0 \ PERCENTAGE ARRAYS FOR COMPUTING EXISTENCE OF LIFrfg14jun85)
1 v: probable
2 head: %likely t: probable ! t;
3 head: probably t: rand% probable @ < t;
4
5 head: % t: CREATE 0 ,
6    DOES> OVER + + @ t;
7
8 ( THIS IS USED TO BUILD ARRAYS WHICH CONTAIN PERCENTAGES
9 THESE %S ARE USED TO ADD OR SUBTRACT FROM A BASE % FOR A
10 TEMPERATURE REGION. THE RESULTING PERCENTAGE, WHEN COMPARED
11 TO A RANDOMLY DERIVED % , WILL DETERMINE IF THERE IS LIFE
12 ON THE PLANET AS A WHOLE, AND ALSO IF THERE IS LIFE IN A
13 PARTICULAR TEMPERATURE REGION.)
0 \ whichguy force current CREATURE attribute file
1 transient
2 ; 2OF 4 ?PAIRS COMPILE 2OVER COMPILe d= COMPILe
3 OBRANCH HERE 0 , COMPILe 2DROP 5 ; IMMEDIATE
4 resident
5 head: 2pick t: dup >r pick r> pick t;
6
7 head: ?2dup t: 2dup or if 2dup then t;
8
9 head: whichguy \ force current attribute file to be referent
10 t: creature dup file# ! record# @ @record drop t;
11
12
13
14
15

( CASE STATEMENT BY CHARLES EAKER )
DECIMAL
: !CSP SP@ CSP ! ;
: ECASE
?COMP CSP @ !CSP 4 ; IMMEDIATE
: EOF
4 ?PAIRS COMPILE OVER COMPILe = COMPILe
OBRANCH HERE 0 , COMPILe DROP 5 ; IMMEDIATE
: ENDOF
5 ?PAIRS COMPILe BRANCH HERE 0 ,
SWAP 2 [COMPILe] THEN 4 ; IMMEDIATE
: ENDCASE
4 ?PAIRS COMPILe DROP BEGIN SP@
CSP @ = 0+ WHILE 2 [COMPILe]
THEN REPEAT CSP ! ; IMMEDIATE
resident

0 \ PROBABILITY ARRAY : CURRENTLY ONE OF A KIND
1 head: MAPS \ [CELL W/LENGTH OF MAP] --- [HI] [LO] FOR DO...LOOP decimal
2 t: DUP @ 2+ RANGE 2* t;
3
4 head: PROBS \ <N> PROBS , N IS NUMBER OF (SINGULAR) ROW VALUES
5 t: CREATE 6 * DUP , here over allot swap 0 fill
6 DOES> 0 4 roll 4 roll 4 roll MAPS
7 DO I 2@ 3 pick = >r 3 pick = r> and
8 IF 1 4 roll DROP rot rot LEAVE THEN
9 6 +LOOP 2DROP ?DUP
10 IF 4 + @ ELSE
11 ." INDEX NOT IN PROBABILITY ARRAY! " unravel quit
12 THEN t;
13
14
15

( RESULT FROM ACCESSING PROBABILITY ARRAY 01/10/84 )
head: CHANCE \ [SAMPLE BYTE] [KEYED ADDRESS] --- [PROB CELL]
t: BEGIN OVER OVER Ce
DUP 100 = NOT >R
> R> AND
WHILE I+ 3+ \ SKIP PAST THIS PROB. AND RESULT
REPEAT t;

head: RESULT t: CHANCE I+ 1.5@ rot DROP t;

\ THE RESULT MAY BE A VALUE, ADDRESSE, ETC.
\ for niches THE PROBABILITY ROW IS 0<AN OFFSET<=15

0 \ store an offset into prob array header
1 transient
2 decimal variable Xttotal 100 Xttotal !
3 : Xtremain 100 Xttotal @ - ;
4 : mark \ row value ---
5 latest pfa maps
6 do i 2@ or 0= if i leave then 6 +loop
7 here over 4 + ! 2!
8 0 Xttotal ! ;
9
10 : %, \ result. 0=(probability<100 ---
11 Xttotal over over @ + c, +! \ compiled prob. is a byte
12 1.5, ; \ the stored result may be a literal, pfa, etc..
13 : Op 0 %, ;
14
15

\ maybe and =chance for probability arrays
transient
: maybe \ row# --- start address in multirow prob array
mark here 2 ;
variable fraction variable quotient

: =chance \ start addr
2 ?pairs ! Xttotal ! \ initial counter
here swap over over - 300 over /mod
quotient ! 100 * swap / dup fraction ! rot rot
do quotient @ over 49 > if I+ then Xttotal +!
Xttotal @ 100 min i c! fraction @ + 100 mod \ patch Op's
4 +loop drop
100 here 4 - c! ; \ fudge final
resident
0 \ start of context object
1 decimal
2
3
4 head: (kng) t; 4 mod if plants else animals then t;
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

rfg13apr84 \ classes shaping routine
    head: shaper
    t: rand% niche c@ (kng) 0 shapes result
    shape 1.5! t;

0 "shape table"
1 start" bilateral"
2 2 probs shapes animals 0 mark
3 s" amorphous" 10 %, s" irregular" 10 %, s" spherical" 15 %,
4 s" radial" 25 %, s" bilateral" 40 %,
5
6 plants 0 mark
7 s" amorphous" 5 %, s" irregular" 5 %, s" spherical" 5 %,
8 s" radial" 30 %, s" bilateral" 55 %,
9 defaultstart

rfg18may84 \ continue classes epiderma
    head: outfit \ --- {exterior}
    t: shape 1.5#
    begin 2dup rand1 rot rot epiderma result
        over 1+ ?dup 0= if drop 1+ then
        until r> r> 2drop r> r> t;
    head: pelts \ runs at classes level
    t: niche c@ (kng) animals =
        if outfit
        else s" surface"
        then exterior 1.5! t;

0 \ probs for animal class surfacing
1 5 probs epiderma start" hair"
2 s" bilateral" mark s" scales" 10 %, s" exoskeleton" 10 %,
3 s" skin" 5 %, s" hair" 5 %, s" feathered surface" 5 %,
4 s" armor" 5 %, s" surface" 10 %, s" patterned surface" 7 %,
5 s" fur" 10 %, -1. !remain %,
6 s" radial" mark s" scales" 10 %, s" exoskeleton" 10 %,
7 s" fur" 10 %, s" skin" 5 %, s" hair" 5 %, s" armor" 5 %,
8 s" surface" 10 %, s" patterned surface" 7 %, -1. !remain %,
9
10 s" spherical" mark
11 s" scales" 10 %, s" fur" 0 %, s" hair" 5 %, s" armor" 5 %,
12 s" surface" 10 %, -1. !remain %,
13 s" irregular" mark s" surface" 100 %,
14 s" amorphous" mark s" surface" 100 %,
15 defaultstart

rfg18may \ generate CLASS.PARMS
    head: class.parms
    t: olhi @+ record# off
    begin whichguy record# @ over <
        while shaper pelts
            shape 1.5# exterior 1.5#
            clih @ 1+ clio @+ 1+ 2dup - \ more than one order?
            if do i record# ! whichguy
                2dup exterior 1.5! 2over shape 1.5!
            loop
        else 2drop
    then 2drop 2drop 1 record# +!
        repeat drop t;
0 \ probs arrays for animal orders ground appendages
1
2 5 probs animal.appendage
3 start" cilia"
4 s" bilateral" mark 0. 20 %, s" leg" 40 %,
5 s" tentacle" 30 %, s" pseudopod" 5 %, s" cilia" Xremain %,
6 s" radial" mark 0. 5 %, s" leg" 30 %,
7 s" tentacle" 40 %, s" pseudopod" 20 %, s" cilia" Xremain %,
8 s" spherical" mark 0. 40 %, s" leg" 5 %,
9 s" tentacle" 5 %, s" pseudopod" 30 %, s" cilia" Xremain %,
10 s" anhorous" mark 0. 20 %, s" leg" 5 %,
11 s" tentacle" 5 %, s" pseudopod" 40 %, s" cilia" Xremain %,
12 s" irregular" mark 0. 20 %, s" leg" 5 %,
13 s" tentacle" 5 %, s" pseudopod" 30 %, s" cilia" Xremain %,
14 defaultstart

rfg05jun84 \ continue surface textures
s" feathered surface" maybe s" curly" Op s" matted" Op start" soft" s" curly" Op s" matted" Op s" downy" Op s" bristly" Op s" bristly" Op s" fuzzy" Op s" fleshy" Op s" leathery" Op s" coarse" Op s" shiney" Op s" soft" Op s" leafy" Op =chance defaultstart
s" scales" maybe
start" soft" s" filmy" Op s" dull" Op s" boney" Op s" chitenous" Op s" leafy" Op s" serrated" Op s" fuzzy" Op s" rubbery" Op s" horny" Op s" plastic-like" Op s" hard" Op s" fleshy" Op s" leathery" Op s" dry" Op s" spongy" Op s" oily" Op s" gnarly" Op s" striated" Op s" bumpy" Op s" crusty" Op s" slick" Op s" jagged" Op s" glassy" Op s" shiney" Op s" crystalline" Op s" rough" Op s" soft" Op s" smooth" Op =chance defaultstart

0 \ textures for surfaces
1 9 probs appearance defaultstart
2 s" surface" maybe start" soft"
3 s" waxy" Op s" downy" Op s" filmy" Op s" dull" Op
4 s" shivering" Op s" metallic" Op s" serrated" Op s" bristly" Op
5 s" fuzzy" Op s" hairy" Op s" warty" Op s" rubbery" Op
6 s" plastic-like" Op s" hard" Op s" fleshy" Op s" leathery" Op
7 s" spongy" Op s" fibrous" Op s" oily" Op s" thorny" Op
8 s" veined" Op s" pocked" Op s" bumpy" Op s" jagged" Op
9 s" dripping" Op s" cracked" Op s" shiney" Op
10 s" smooth" Op s" sticky" Op s" gooey" Op s" gummy" Op
11 s" dry" Op s" horny" Op s" mucousy" Op s" soft" Op
12 s" glassy" Op s" crystalline" Op s" gnarly" Op =chance
13 defaultstart
14
15

rfg04jul84 \ continue (patch) surface textures
s" armor" maybe
start" soft" s" filmy" Op s" dull" Op s" boney" Op s" chitenous" Op s" horny" Op s" plastic-like" Op s" hard" Op s" leathery" Op s" dry" Op s" thorny" Op s" gnarly" Op s" striated" Op s" pocked" Op s" bumpy" Op s" crusty" Op s" shiney" Op s" crystalline" Op s" rocky" Op s" rough" Op s" smooth" Op =chance defaultstart

0 \ continue surface textures
1 s" skin" maybe s" waxy" Op s" filay" Op s" dull" Op
2 s" leafy" Op s" mucousy" Op s" hairy" Op s" warty" Op
3 s" horny" Op s" plastic-like" Op s" hard" Op s" fleshy" Op
4 s" dry" Op s" spongy" Op s" oily" Op s" veined" Op s" pocked" Op s" hard" Op s" leathery" Op s" dry" Op s" thorny" Op
5 s" coarse" Op s" bumpy" Op s" crusty" Op s" slick" Op
6 s" cracked" Op s" shiney" Op s" wet" Op s" rough" Op s" soft" Op s" soft" Op
7 s" dripping" Op s" sticky" Op s" gooey" Op s" gummy" Op
8 s" chitenous" Op s" leathery" Op s" rubbery" Op =chance
9 s" hair" maybe s" flowing" Op s" wirey" Op s" tangled" Op
10 s" matted" Op s" bristly" Op s" fuzzy" Op s" oily" Op
11 s" curly" Op s" shiney" Op s" smooth" Op s" soft" Op
12 s" coarse" Op =chance
13 s" fur" maybe s" wirey" Op s" tangled" Op s" curly" Op
14 s" matted" Op s" bristly" Op s" fuzzy" Op s" oily" Op
15 s" coarse" Op s" shiney" Op s" smooth" Op s" soft" Op =chance

rfg04jul84 \ finish surface textures
s" exoskeleton" maybe
start" soft" s" filmy" Op s" dull" Op s" bonev" Op s" chitenous" Op s" horny" Op s" plastic-like" Op s" hard" Op s" leatherv" Op s" dry" Op s" thorny" Op s" gnarly" Op s" striated" Op s" pocked" Op s" bumpy" Op s" rough" Op s" smooth" Op =chance defaultstart
s" patterned surface" mark 0. 100 %,
0 \ weapon feature probability array
1 2 probs weaponry
2 animals 0 mark
3 0. 30 %, s" mandible" 5 %, s" teeth" 5 %,
4 s" beak" 5 %, s" claws" 5 %, s" quills" 5 %, s" pincer" 5 %,
5 s" tusk" 5 %, s" horn" 5 %, s" stinger" 5 %, s" poison sac" 5 %,
6 s" acid sac" Iremain %,
7 plants 0 mark
8 0. 20 %, s" thorns" 30 %, s" poison sac" 20 %,
9 s" acid sac" Iremain %,

\ movement mode for beings with legs
start" sessile"
6 probs legg \ indexed by gravity
1. mark s" walking" 5 %, s" hopping" 10 %,
   s" jumping" 30 %, s" leaping" 55 %,
2. mark s" walking" 10 %, s" hopping" 15 %,
   s" jumping" 30 %, s" leaping" 45 %,
3. mark s" walking" 15 %, s" hopping" 20 %,
   s" jumping" 30 %, s" leaping" 35 %,
4. mark s" walking" 35 %, s" hopping" 30 %,
   s" jumping" 20 %, s" leaping" 15 %,
5. mark s" walking" 45 %, s" hopping" 30 %,
   s" jumping" 15 %, s" leaping" 10 %,
6. mark s" walking" 55 %, s" hopping" 30 %,
   s" jumping" 10 %, s" leaping" 5 %,
defaultstart

0 \ decorative feature probability array
1 2 probs decorations
2 plants 0 mark
3 s" protrusion" 5 %, s" flowers" 15 %, s" fruits" 4 %,
4 s" berries" 4 %, s" projection" 5 %, s" bark" 4 %,
5 s" bulbs" 5 %, s" leaves" 20 %, s" vines" 10 %,
6 s" stem" 10 %, s" branches" Iremain %,
7 animals 0 mark
8 s" snout" 5 %, s" feeler" 3 %, s" shell" 5 %,
9 s" protrusion" 4 %, s" crest" 2 %, s" mane" 2 %,
10 s" ear" 7 %, s" compound eye" 9 %, s" eye spot" 7 %,
11 s" eye stalk" 7 %, s" eye" 10 %, s" head" 9 %,
12 s" mouth" 5 %, s" whiskers" 3 %, s" plumes" 2 %,
13 s" projection" 4 %, s" tata" 1 %, s" hooter" 1 %,
14 s" bazmango" 1 %, s" fendibular extremulator" 3 %,
15 s" tail" Iremain %,

\ orders sizing and setting class fields
rfq18apr85
head: sizing
t: record# ê r) (planet) 1.5#ê
>c+s plan-mass ê 100 / 5 min 1+ iclose
6 swap - 20 * peak ! 10 100 slip! 12 / 1+ 1 max 9 min
r> record# ! whichguv size.index c! t;

head: spec>color
t: rput )r )r (system) 1.5# )c+s @inst-species
ecase ascii M eof ( red) 1 endof ascii K eof ( orange) 9 endof
ascii G eof ( yellow) 11 endof ascii F eof ( white) 24 endof
ascii A eof ( green) 15 endof ascii B eof ( blue) 19 endof
ascii O eof ( very blue) 27 endof
abort" Spectral class not found" endcase iclose
r> r) rget t;

0 \ #of... legs
rfq18jun84 \ color selection for all plants orders
rfq20may84
head: chloro \ lo,hi ---
t: record# ê r) 2dup rrnd dup
rê record# ! whichguv reddest c! swap ! 27 min
rrnd r> record# ! whichguv bluest c! drop t;

head: phyl! \ runs before kingdoms
t: spec>color ( yellowish green) 13 over (
   if drop ( brownish green) 14
      ( purple) 22
   else ( yellow) 11 <
      if ( red) 1
         ( yellowish orange) 10
      else ( copper-colored) 8
         ( blue) 19 then then t;
0 \ color selection forall plants orders
1
2 head: dye
3 t: rput >r >r niche cê (kng) animals =
4   if ( red ) 1 ( black ) 26
5   else coin
6   if ( multi-colored ) 23
7     ( black ) 26
8   else phyll
9     then
10    then r> r> rget whichguy chloro t;
11
12 head: ?pure \ color object --- object,t!flag if pure color
13 t: rput >r >r 2dup >cs \ color object --- object,fla
14 @inst-species 7 = iclose r> r> rget t;
15

0 \ select weapon
1
2 head: fortify
3 t: rand% niche cê (kng) 0 weaponry result 2dup or
4   if ?s if 255
5     else ? , if 0
6     else !
7     then
8     then dup
9     then w# c! w.append 1.5! t;
11
12 head: decorate
13 t: rand% niche cê (kng) 0 decorations result
14 d.append 1.5! t;
15

0 \ animate #of legs
1 decimal
2 head: trimming
3 t:   d.append 1.5# 2dup or
4   if ?
5     if 1
6     else ?s 0=
7     if rand% shape 1.5# #legs result drop
8       dup 1b / 0= if 1+ then
9     else 0
10     then
11     then
12     else 0
13     then d# c! 2drop t;
14
15

rfq20mayB \ flying generation
XX grounded 30 , 10 , 0 , -30 , -100 , -100 ,
XX bouyant -50 , 0 , 20 , 40 , 50 ,
v: .fly v:.large
head: 5'0 t: 0 0 0 0 0 t;
head: ?fly \ --- ?flying.size.index
t: record# ê>r
(planet) 1.5# >cs plan-mass ê 100 / 5 min 1+
dup >r grounded atmo.density cê iclose
dup >r bouyant +
ô 100 constrain
r> r> - 5 + dup * 9 /
r> record# ! whichguy t;
head: ?large t: size.index cê .large ê < t;
head: ?fly t: ..fly ê rand1 < t;

\ continue setting flying orders
head: elevate \ call only after ground appendage set
t: record# ê>r ?fly .large ! .fly !
niche cê (kng) animals = ?large and
if .fly ê rand1 <
  if rand% 80 <
    if s" wing" s" flying"
      else s" float sac" s" floating" then
        coin 1+ 2+
    else 5'0 then
else ?large if ?fly if coin if s" float sac" s" floating" !
else 5'0 then else 5'0 then else 5'0 then
then r> record# ! whichguy
  a# c: a.mobility 1.5! a.append 1.5! t;

rfq19jun8 \ plant mobility
v: Xmobile
head: ?mobile \ --- [Xmobile] for plants; all animals move
t:   plants ê dup
     if drop 30 peak ! 0 40 slip! \ this is the 'y' value
     25 +
     then t; \ leaves either 0 or some useable percentage
\ remember: peak is really scaled 256 100 /* (still??)
0 \ continue with plants/animals
1
2 head: nubile
3 t: ?mobile ?mobile !
4 niche cê (kng) plants =
5 if ?mobile & niche cê (producer) 02 =
6   if 25 - 0 max then
7     randX >
8     if s' mobile"
9     else s' sessile"
10     then
11   else s' mobile"
12 then g.mobility 1.5! t;
13
14

rfg04jun84 \ setting ground movement mode
head: movea t; g# cê 0= if s" moving" else
g.append 1.50 ?move then t;

head: movep t; g.mobility 1.50 s" mobile" d=
if s" crawling" else s" sessile" then t;

head: movem t: record# ê >r
niche cê (kng) animals =
if movea else movep then
r> record# ! whichguy g.mobility 1.5! t;

0 \ choose animals orders ground appendage (and plants) rfg05jun8
1
2 head: walk \ [order] --- sets ground appendage
3 t: rand% shape 1.50
4 animal.appendage result t;
5
6 head: stroll
7 t: niche cê (kng) animals =
8   if walk
9   else g.mobility 1.50 s" mobile" d=
10   if rand2 35 <
11     if s" sessile" g.mobility 1.5! 0 0
12     else s" tentacle" then
13   else 0 0 then
14 then whichguy g.append 1.5! t;
15

rfg05jun8 \ animate #of legs
head: animate
t:   g.append 1.50 r>r i i or
if i i' ?s not
if ?.
if 255
else rand2 shape 1.50 #legs result drop
then
else 255
then r> 2drop r> dup g# c!
0= if 0 0 g.append 1.5! then
then r> r> 2drop t;

0 \ choosing ground movement mode
1
2 head: ?move \ [ground appendage] --- [mobility mode]
3 t: ecase s" tentacle" 2of s" crawling" endof
4   s" pseudopod" 2of s" oozing" endof
5     s" cilia" 2of s" creeping" endof
6     s" leg" 2of rand% (planet) 1.50 >c+s
7 plan-mass @ 100 / 5 min 1+ iclose 0 legg result endof
8     0 0 of shape 1.50 2dup s" spherical" d=
9     if 2drop s" rolling" else s" bilateral" d=
10     if s" slithering" else s" moving" then then endof
11 abort" something wrong in ?move " endcase t; exit
12
13
14
15

rfg08jun84 \ finish surface textures
head: texturize
t: rand2 exterior 1.50
appearance result texture 1.5! t;
54

0 \ copying order information: stack, retrieve and drfql4jun85) \ B10 module caller
1
2 head: do.oparms
3 t: sizing dye fortify decorate trimming
4 elevate nubile stroll animate movem texturize t;
    bio plhi off ov-cancel
    dio save-buffers ov-cancel
    plhi @
    if c+oparms ov-cancel then ;

55

0 \ copying minimal information: regions and niches rfgl4jun85)
1 head: order.parms
2 t: plhi @ l+ record# off
3 begin whichguy record# @ over <
4 while do.oparms
5 orhi @ l+ record# !
6 repeat drop t;
7 : c+oparms class.parms order.parms ;
8
9 exit
10 cr ." ova= " ova ?
11 cr ." t-dp= " t-dp ?
12 cr ." +2= " t-dp 2+ ?
13 cr ." +4= " t-dp 4 + ?
14 cr ." here= " here u.

56

0 \ OVERLAY SUFFIX: SETTING CLASS/ORDER AFIELDS   rfgl4jun85)
1 trace @ trace off dispose trace !
2 close-overlay
3 89 overlay hp-ov
4 ho-ov
5
6 forth definitions
7 : c+oparms \ sets class and order creatures afields
8   hp-ov hiparms c+oparms
9   save-buffers ov-cancel ;
10
11 ov-cancel save-buffers
12 31 width !