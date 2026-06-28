0 (OVERLAY PREFIX: HEAL-DV OVERLAY ----------------------
1
2 \ load screen for healer
3 \ start of roster stuff
4 \ more roster: rdelete, role-call
5 \ ?all-well, ?all-dead
6 \ medical officer's skill level>time
7 \ heal each crewmember
8 \ general window words; positioning
9 \ .vits prints vitality ratings in Vitality window
10
11 \ index to field case
12 \ highpt + sweepstk
13 \ replacing deceased member with best fit
14 \ general case replacement
15 (OVERLAY SUFFIX: HEAL-DV OVERLAY ----------------------
0 OVERLAY PREFIX: HEAL-OV OVERLAY ----------------------rfg29jun85)
1 ov-cancel 8 width
2 v= healtime \ how long to delay before treating
3 2v= lastappoint \ time of the last appointment
4 create roster 18 allot \ 6 iaddr's
5
6 ROSTER 18 0 FILL
7
8 vocabulary healer immediate
9 118 open-overlay
10 healer definitions
11 800 TRANS-ALLOT
12 newt-dp
13
14
15

\ start of roster stuff
head: raddr \ index --- addr ; within roster
t: 3* roster + t;
head: rclear \ clear roster array
t: roster 18 0 fill t;
head: rinstall \ iaddr --- ;install into array if not there
t: 6 0 do i raddr \ cell address
    1.5@ over d= \ already there?
    if leave
    else i raddr 1.5@ or 0= \ empty slot
        if 2dup i raddr 1.5! leave then
        then
            loop 2drop t; \ no extra stack value, even if err

\ more roster: rdelete, role-call
: role-call
rclear
*assign-crew >c set-current
inst-sib 17 + \ first address
6 0 do i 3* over + 1.5@ >c set-current
    *vit c@ if ci rinstall then iclose
loop drop iclose ;

\ load screen for healer
rfg03may85 \ ?all-well, ?all-dead
rfg29jun85
: ?all-smthng \ 0 or 100 --- I check if all same condition
>r 1 roster
6 0 do i 3* over + 1.5@ 2dup or
    if >c set-current *vit c@ iclose j =
    else 2drop 1 (if blank slot, don't consider)
    then rot and swap loop
    r> 2drop ;
: ?all-well 100 ?all-smthng dup 0= ?heal ! ;
: ?all-dead 0 ?all-smthng ;
0 \ medical officer's skill level>time                rfg14may85)    \ .vits prints vitality ratings in Vitality windowrfg27may85)
1 \ decided to include dr's vitality also, + skill
2
3 head: medskill \ --- healtime ;
4 t:   assign-crew >c set-current
5     doctor 1.50 >c set-current \ get med officer
6     360 ^med c6 ^vit c6 + - 100 * \ from 1000 to 35900 jiffs
7     cdrop iclose t;
8
9
10
11
12
13
14
15

0 \ heal each crewmember                              rfg29jun85)
1 head: (heal)
2 t:   role-call \ refresh- other processes may change crewlist
3 ?all-well not
4     if 6 0 do i raddr 1.50 2dup or \ anybody in this slot
5         if >c set-current
6             ^vit c6 ?dup \ don't do if dead
7             if "sta c6 3 > \ under treatment
8                 if 2+ else 1+ then
9                 100 min ^vit c!
10             then iclose \ crewmember
11         else 2drop
12     then
13     loop
14     then medskill healtime ! t; \ new healing rate

0 \ general window words; positioning                 rfg14may85)    \ index to field case
1
2 head: vitwindow
3 t:   131 83 09 19 window t;
4
5 head: wpos \ x,y ---
6 t:   swap 4 * \ width of characters
7     wleft & 2+ + \ horizontal offset
8     wtop & l- \ vertical offset
9     rot 7 * - \ width of characters
10     pos. t; \ position it

case >skill
1 is 'sci  2 is 'nav  3 is 'eng
4 is 'cmc  5 is 'med others abort
0 \ highpt + sweepstk
1
2 v: highpt \ highest value stored
3 v: winner ! allot \ addr of one with highest rating
4
5 head: sweepstk \ field index --- ; set highpt and winner
6 t: 0 highpt ! \ before first pass
7 #assign-crew >c set-current captain 1.5@ winner 1.5!
8 inst-sib 17 +
9 6 0 do i 3@ over + 1.50 >c set-current \ which crewmember
10 over >skill c@ dup highpt ê > \ get field, then value
11 if ci winner 1.5! highpt ! \ new winner
12 else drop \ skill
13 then iclose \ crewmember
14 loop 2drop iclose t; \ #assign

( OVERLAY SUFFIX: HEAL-OV OVERLAY ----------------------rfg12jul85)
t-dp 4 ê t-dp ê - ." TransBytes= " . cr
trace ê trace off dispose trace !
close-overlay
118 overlay heal-ov heal-ov

forth definitions
: (obits) heal-ov healer obits ;
: (.vits) heal-ov healer .vits ;
: (heal) heal-ov healer heal ;
: (role) heal-ov healer role-call ;
: obits ' (obits) module ;
: heal ' (heal) module ; \ module callers used on ship
save-buffers ov-cancel 31 width !

0 \ replacing deceased member with best fit
1
2 head: obitcapt \ special case for captain->science officer
3 t: #assign-crew >c set-current
4 captain 1.5@ >c set-current
5 ^vit c@ 0=
6 if ci >c set-current sci-off 1.50
7 captain 1.5! iclose
8 then iclose t;
9
10 head: clrmemb t: ^sci 6 0 fill t;

\ ?appoint test

?appoint \ --- true if time to heal; sets counter
time 2@ lastappoint 2@ healtime @ 0 d+ d>
?heal @ and
if time 2@ lastappoint 2! 1
else 0
then ;

\ stuff into crew cycle elapsed test for tasker

0 \ general case replacement
1 head: (obits)
2 t: #assign-crew >c+s captain
3 6 1 do i 3@ over + 1.50 >c+s \ each crewmember
4 ^vit c@ 0= \ is deceased
5 if clrmemb iclose i sweepstk winner 1.5@
6 i 3@ 4 pick + 1.5!
7 else iclose then \ crewmember
8 loop drop iclose t; \ #assign
9
10 : obits (obits) obitcapt ;
11
12 : heal obits (heal) ;