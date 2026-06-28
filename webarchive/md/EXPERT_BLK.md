0 ( EXPERT - Variables and constants )
1
2 V= COND-CNT
3
4 1 C= TRUE
5 0 C= FALSE
6 255 C= UNKNOWN
7
8 0 C= RULELIM ( addr of rule limit byte field)
9 0 C= CONDLIM ( addr of condition limit byte field)
10 0 C= RULECNT ( addr of rule count byte field)
11 0 C= RULEARR ( addr of rule array)
12 0 C= CONDARR ( addr of condition pfa array)
13 0 C= CFLGARR ( addr of condition flag array)
14
15

2-26-85) ( EXPERT - EXPERT )
: EXPERT { #conditions #rules -- , (name) \ compile an expert }
( Defined word leaves a truth value to indicate if any )
( rules were satisfied when executed.)
COND-CNT OFF
CREATE HERE OR C, C, 0 C, R >EXPERT
RULELIM Ce 2+ CONDLIM Ce 3 + + ALLOT
DOES>
DUP >EXPERT >V
RULEARR DUP RULECNT Ce 2+ + SWAP
DO I @ EXECUTE-RULE
IF V> DUP >EXPERT NOT >V LEAVE
I RULEARR - 2/ 2/ 2* RULEARR +
DUP @ I @ SWAP I ! SWAP ! THEN
2 /LOOP V> NOT ;

2-26-85) ( EXPERT - --> ?INDEX (transient words) )
--> ( <word-name> -- pfa \ search dictionary for pfa of word)
(compile) '

?INDEX ( cond-pfa -- index or -1 \ search condition array )
( for index number or flag failure.)
>R -1 ( null-index-marker -- cond-pfa)
COND-CNT @ 2* 0
DO CONDARR I + @ J = ( search for condition)
IF DROP I 2/ LEAVE THEN
2 /LOOP R> DROP ;

0 ( EXPERT - XC# C! )EXPERT DISTRACT
1
2 : XC# ( addr -- 7/Bb ) Ce 127 AND ;
3
4 : C#! ( c addr -- \ byte +!) DUP Ce ROT + SWAP C! ;
5
6 : EXPERT ( pfa-expert -- \ set reference constants for expert)
7 OR I ' RULELIM ! I+ ' CONDLIM ! I 2+ ' RULECNT !
8 RX 3 + ' RULEARR ! RULELIM Ce 2+ RULEARR + ' CONDARR !
9 CONDLIM Ce 2* CONDARR + ' CFLGARR ! ;
10
11 : DISTRACT ( expert-pfa -- \ clear short-term memory of expert)
12 >EXPERT CFLGARR CONDLIM Ce UNKNOWN FILL ;
13
14
15

2-26-85) ( EXPERT - EXECUTE-RULE )
EXECUTE-RULE ( addr -- f \ attempt to satisfy each predicate)
( in the rule at addr and if satisfied execute the action and )
( report rule satisfaction.)
5 OR TRUE
( t -- \ predicate accum )
6 I 3 + DUP I Ce + SWAP ( for each predicate)
7 DO CFLGARR I XC# + Ce DUP UNKNOWN = ( t t/f ?unk --)
8 IF DROP CONDARR I XC# 2* + e EXECUTE NOT NOT
9 DUP CFLGARR I XC# + Ce ! THEN ( t t/f -- )
10 I Ce 128 AND NOT NOT = AND ( t -- )
11 DUP 0= IF LEAVE THEN
12 I /LOOP DUP
13 IF R> I !+ e EXECUTE R> THEN
14 R> DROP ;

2-26-85) ( EXPERT - CONDITION (transient words) )
: CONDITION ( <word-name> -- index OR -1 \ find condition)
( index in condition array and possibly install a new )
( OR flag end of cond.)
--> R
( -- pfa \ get pfa of next word)
I ' --> = NOT
IF CONDLIM Ce COND-CNT @ > NOT ABORT"Condition overflow"
I ?INDEX ( cond-index or -1 -- )
DUP OK
IF DROP COND-CNT @ I OVER 2* CONDARR + ! ( install cond)
I COND-CNT +! THEN
ELSE -1 ( indicate end of conditions)
THEN
R> DROP ;
0 ( EXPERT - RULE:   {transient words} )
1 : RULE: ( <cond> {TF}, .... <cond> {T/F} --> <action> \ )
2 ( compile a rule for the current expert)
3 RULELIM C@ RULECNT C@ > NOT ABORT* Rule overflow*
4 HERE O C, ' NOP ,      ( lay down rule head place holders)
5 BEGIN
6 CONDITION DUP OK NOT
7 IF [COMPILE] ' DUP ' TRUE = OVER ' FALSE = OR NOT
8 ABORT* TRUE or FALSE needed"
9 EXECUTE 128 * + C,    ( lay down predicate)
10   1 OVER C+! 0        ( increment predicate count)
11 THEN
12 UNTIL -->            ( -- rule-pfa action-pfa)
13 OVER 1+ !            ( store action pfa in rule)
14 RULECNT C@ 2* RULEARR + ! ( store rule-pfa in expert head)
15 1 RULECNT C+! ;

( ANIMAL EXPERT)
exit \ 30 CONDITIONS 30 ACTIONS
30 30 EXPERT ZOOKEEPER
: ZOO
." WELCOME TO THE ZOO. CHOOSE AN ANIMAL & I'LL GUESS" CR
." WHICH ONE IT IS :=" CR
." FROG TURTLE CLAM CAT DOG PIG COW TIGER ZEBRA FLOUNDER " CR
." ALLIGATOR SNAKE BIRD STRAWBERRY PLATYPUS SPEMIN " CR
." CHAMELEON " CR
CR
BEGIN ' ZOOKEEPER DISTRACT
ZOOKEEPER 0= IF CR ." I GIVE UP" THEN
CR CR ." PLAY AGAIN? (Y/N) "
KEY DUP EMIT 95 AND ASCII Y = CR NOT
UNTIL ;

( ANIMAL EXPERT)
exit
: ?Y/N ( nfa -- t \ ask a yes/no question)
ID . ." ? (Y/N) "
KEY DUP EMIT 95 AND ASCII Y = CR :

: AT: ( <attribute> -- \ create and attribute predicate)
CREATE
DOES) NFA ?Y/N ;

: AN: ( <animal> -- \ create an animal predicate)
CREATE DOES) ." IS IT A(N) " NFA ?Y/N CR
IF ." I knew it!" ELSE ." Your lying!" THEN ;

( ANIMAL EXPERT)
exit
AT: FEATHERS AT: SCALES AT: NO.LEGS AT: WARM.BLOODED
AT: LAYS.EGGS AT: HORNS AT: FUR
AT: SHELL AT: TEETH AT: LEAVES AT: FLOWERS
AT: FRUIT AT: LIVES.IN.WATER AT: LIVES.ON.LAND
AT: JUMPS AT: PURRS AT: HAS.STRIPEs AT: EATS.MEAT
AT: BARKS AT: DINKS AT: MIGRATORY.EYES
AT: TAIL AT: CAMOFLAGE
AN: FROG AN: TIGER AN: PLATYPUS
AN: TURTLE AN: ZEBRA AN: CHAMELEON
AN: CLAM AN: ALLIGATOR
AN: CAT AN: SNAKE
AN: DOG AN: BIRD
AN: PIG AN: STRAWBERRY
AN: COW AN: SPEMIN AN: FLOUNDER
0 (ANIMAL EXPERT)
1 exit
2 RULE: FUR TRUE PURRS TRUE --> CAT
3 RULE: FUR TRUE BARKS TRUE --> DOG
4 RULE: FUR TRUE HORNS TRUE --> COW
5 RULE: FUR TRUE HORNS FALSE EATS.MEAT FALSE HAS.STRIPE TRUE --> ZEBRA
7 RULE: FUR FALSE OINKS TRUE --> PIG
8 RULE: HAS.STRIPE TRUE EATS.MEAT TRUE --> TIGER
9 RULE: LEAVES TRUE FRUIT TRUE --> STRAWBERRY
10 RULE: LAYS.EGGS TRUE FUR TRUE --> PLATYPUS
11 RULE: LIVES.IN.WATER TRUE LIVES.ON.LAND TRUE SHELL FALSE --> FROG
13 RULE: LIVES.IN.WATER TRUE LIVES.ON.LAND TRUE SHELL TRUE --> TURTLE

0 (ANIMAL EXPERT)
1 exit
2
3 RULE: LIVES.IN.WATER TRUE LIVES.ON.LAND FALSE SHELL TRUE --> CLAM
5 RULE: LIVES.IN.WATER TRUE LIVES.ON.LAND TRUE SHELL FALSE --> ALLIGATOR
7 RULE: LIVES.IN.WATER TRUE LIVES.ON.LAND TRUE SHELL FALSE --> SNAKE
9 RULE: FEATHERS TRUE --> BIRD
10 RULE: LAYS.EGGS FALSE MIGRATORY.EYES TRUE --> SPEMIN
11 RULE: LAYS.EGGS TRUE MIGRATORY.EYES TRUE --> FLOUNDER
12 RULE: CAMOFLAGE TRUE SCALES TRUE --> CHAMELEON
14 \ END OF ANIMAL RULES