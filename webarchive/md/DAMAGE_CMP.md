0 \ overlay prefix----------DAMAGE----------------------
1 \ basic routines
2 \ instance and species variables: VESSEL
3 \ instance and species variables: SHIP
4 \ crew variables
5 \ dist
6 \ refresh auxiliary screen
7 \ calculate damage from alien laser
8 \ damage a crew member- setup
9 \ wounded array
10 \ end game and hull check
11 \ random# to damage field case
12 \ random# to damage field case
13 \ find-resource
14 \ .wounded
15 \ crew-damage
16 \ crew-damage
17 \ pdamage
18 \ do-pdamage, do-pldamage
19 \ mcalc drain-shield
20 \ drain-armor
21 \ hull-damage, etal
22 \ random# to damage area case
23 \ distribute damage mechanism
24 \ do-damage for a particular missile, to ship
25 \ explode, for missiles
26 \ do-mdamage for a particular missile, to ship
27
28 \ which missile damage routine to execute
29 \ which laser damage routine to execute
30
31
0 overlay prefix----------DAMAGE----------------------(rfg18oct85) \ instance and species variables: SHIP (rfg22oct85)
1
2 5 width !
3 vocabulary damage-voc immediate
4 i33 open-overlay
5 damage-voc definitions
6 i500 trans-allot newt-do
7
8
9
10
11
12
13
14
15

\ instance and species variables: SHIP (rfg22oct85)
20 c: sship
sship 11 ifield: xhull-pts sship 18 l ifield: xarm-cl
sship 19 l ifield: xengine-pts sship 20 l ifield: xeng-cl
sship 21 l ifield: xsensor-pts sship 22 l ifield: xsen-cl
sship 23 l ifield: xcomm-pts sship 24 l ifield: xcom-cl
sship 25 l ifield: xshield-pts sship 26 l ifield: xshd-cl
sship 27 l ifield: xmissile-pts sship 28 l ifield: xmis-cl
sship 29 l ifield: xlasers-pts sship 30 l ifield: xlas-cl
sship 48 2 ifields: shield-cnt sship 69 4 ifield: xstatus
sship 50 2 ifields: armor-cnt
sship 73 l ifield: xheading

61 20 l ifield: #ships-destroyed

1

0 \ basic routines (rfg02oct85) \ crew variables (rig18oct85)
1 head: >flaq t: 0= 0= t; \ insures Obit set
2
3 head: rand% t: l 100 rrnd t;
4
5 head: ship-coords l --- x,y
6   t: xabs @ yabs @ t;
7
8 head: ves-coords l --- x,y \ assume pointed to ci vessel icon
9   t: @ix @iy t;
10
11 head: @evx t: inst-x @ inst-y @ t;
12
13 head: ship)c t: *ship )c+s t;
14
15

v= mclass \ missile class: ditto below
2v= mrdrs \ gets stuffed when missile call is made by combat

head: @mclass t: mclass cê 15 and t;
head: @rclass \ resource addr --- value
t: cê 7 and t;

2

0 \ instance and species variables: VESSEL (rfg22oct85) \ dist (rfg22oct85)
1 decimal 25 c: vessel
2
3 vessel 12 2 afield ves-armormpts
4 vessel 14 2 afield ves-shieldpts
5 vessel 18 l afields: ves-missile
6 vessel 19 l afields: ves-laser
7 vessel 21 l afield ves-element
8
9 vessel 12 l ifields ves-speed
10 vessel 23 4 ifields: ves-last-fired
11 vessel 18 2 ifield ves-armor-hits
12 vessel 20 2 ifield ves-shield-hits
13 vessel 11 l ifield: ves-heading
14 vessel 18 l ifield ves-debris
15

head: mcords t: mrdrs dê t;
\ returns missile coords, as stuffed

head: dist \ x,y,x1,y1 --- distant
t: rot - dup + >r
    - dup * 0 r> 0 d+ sort t;

head: Omax! \ decrement,field --- sets field to 0 or more
t: >r rE ifldè swac - 0 max r> ifld! t;

head: +!destroy
t: (encounter) 1.5@ )c+s
    1 #ships-destroyed dup cê rot + swap c! iclose t;
0 \ refresh auxiliary screen
1
2 ovdbars c: #ov/damage
3 ov/status c: #ov/status
4 'nop c: #nop
5
6 case #aux>module
7 1 is #ov/status 3 is #ov/damage others #nop
8
9 head: refresh-aux t: #aux ê #aux>module module t;
10
11 head: ?shields-up
12   t: %status cê 8 and >flag t;
13
14

(rfql3oct85). \ wounded array
create wounded 6 allot \ hold offset into roster of injured
(rfql3oct85)
v= #wounded #wounded off
head: !wound \ offset# ---
t: wounded dup ô + swap do i cê over =
    if drop leave \ already in array
    else i cê 255 =
        if i c! 1 #wounded +! leave then
        then loop t:
head: init-wound t: wounded ô 255 fill #wounded off t;

0 \ calculate damage from alien laser
1
2 create ldamage 0 , 30 , 70 , 120 , 170 , 220 ,
3 \ damage per laser class
4
5 head: lcalc \ parameter --- damage points ( vessel --- vessel )
6 t: yr @xy ship-coords dist
7 70 swap -
8 r) ifdê 2* ldamage + ê *
9 70 / t;
10
11 head: alien-lcalc t: ' ves-laser lcalc t;
12
13 head: player-lcalc t: ' %las-clis lcalc t;
14

(rfql1oct85) \ end game and hull check
(rfql2oct85)
head: end-game
t: yellow 'color bfill red 'color
    " HULL DESTROYED - RESTART GAME ".tty
\ begin ?terminal until t;
begin again t; \ hah!

0 \ damage a crew member- setup
1 v: #crew-damage
2
3 head: ?injure \ -- flag! true if are to injure
4 t: rand% 70 < t;
5
6 head: #injure \ --- damage
7 t: 10 #crew-damage @ 1+ rrnd
8   ^dur cê / t;
9
10
11

(rfql1oct85) \ random# to damage field case
(rfql1oct85)
head: ?resource t: create ,,
    does> dê ifdê 7 and >flag >r \ check-class)0
        ifdê >flag r> and t;
\ leaves True flag if resource exists

'zhull-pts ' %arm-clis ?resource hull-check
'zengine-ppts ' %eng-clis ?resource engine-check
'zsensor-ppts ' %sen-clis ?resource sensor-check
'zcomm-ppts ' %com-clis ?resource comm-check
'zmissile-ppts ' %mis-clis ?resource miss-check
'zlaser-ppts ' %las-clis ?resource laser-check
'zshield-ppts ' %shld-clis ?resource shield-check

head: crew-check t: roster 1.5@ or >flag t;
\ see if first slot is filled: if not, no crew!!
0 \ random# to damage field case
1 case #>field \ check field for existance of resource
2 1 is hull-check
3 2 is engine-check
4 3 is sensor-check
5 4 is comm-check
6 5 is miss-check
7 6 is laser-check
8 7 is crew-check
9 8 is shield-check
10 others 0= \ return false
11 \ returns true flag if resource exists (to be destroyed!)
12
13

0 \ find-resource
1 head: ?any-resources \ --- flag! true if any on player's ship
2 t: rsrc 9 0 fill #rsrc off
3 0 9 1 do i #>?field dup
4     if i #rsrc @ rsrc + c! 1 #rsrc +!
5     then or loop t; \ also sets lookup array for choosing
6
7 head: find-resource
8 t: ?any-resources
9     if 0 #rsrc @ rrnd rsrc + c@ \ holds valid resource#
10     then t;
11
12

0 .wounded
1 head: wounds \ position set by .tty of name
2 t: "vit c@ dup >r 0=
3     if " KILLED"
4     else r@ 1 21 within
5         if " CRITICALLY "
6         else r@ 21 51 within
7             if " HEAVILY "
8             else r@ 51 81 within
9                 if " MODERATELY "
10                 else " SLIGHTLY "
11                 then
12                     then type " WOUNDED "
13                     then type r> drop t;
14

\ crew-damage
(rfg09oct85)
head: .wounded
t: #wounded c?dup
    if white !color
        0 do i wounded + c@ 3t roster + 1.5@ 2dup or
    if )c+s 'name count-trailing .tty
        ." IS " wounds iclose
    else 2drop
    then loop
    then #wounded off t;

(rfg22oct85)
: destroy-ves 43 !id 8 ves-heading c!
    white !color >display " ALIEN SHIP DESTROYED " .tty
    0 ves-speed c! \ lose damage; now debris !
    ves-element ves-debris 7 move 24 !inst-species +!destroy ;

\ crew-damage
(rfg18oct85)
head: crew-damage \ damage --- \ apply to crew members
t: #crew-damage ! init-wound
    roster dup 18 + swap
    do i 1.5@ 2dup or
        if ?injure
            if )c+s #injure
                ."vit Omax-! iclose
                ; roster - 3 / !wound
            else 2drop
            then
        else 2drop leave ( never any gaps in roster )
    then 3 +loop t;

\ pdamage
(rfg09oct85)
(rfg22oct85)
: pdamage \ damage --- { vessel --- vessel }
    ves-shield-hits @
    ves-armor-hits @ null d= \ get both fields!
    if drop destroy-ves \ no more damage possible
    else ves-shield-hits @ 0=
        if ' ves-armor-hits Omax-!
        else ' ves-shield-hits Omax-!
    then
    then :
0 \ do-pdamage, do-oldamage
1
2 head: do-pdamage \ coords,damage --- ! apply to alien vessels
3 t: r) ilocal @ ?icons-at ?dup if
4   rè swap 0 do beep
5   dup rot pointicon
6   èil èih )cs
7   èinst-species 24 = not \ avoid dead ships
8   if pdamage
9   else drop \ no damage to our own ship
10   then iclose loop drop then r) drop t;
11
12 head: do-oldamage t: player-icalc do-pdamage t;
13
14

(rfg22oct85) \ hull-damage, etal
(head: hull-damage \ damage --- ! affect hull
t: ' xhull-pts Omax-! t;
head: engine-damage t: ' xengine-pts Omax-! t;
head: sensor-damage t: ' xsensor-pts Omax-! t;
head: com-damage t: ' xcom-pts Omax-! t;
head: miss-damage t: ' xmissile-pts Omax-! t;
head: shield-damage t: ' xshield-pts Omax-! t;
head: laser-damage t: ' xlaser-pts Omax-! t;
\ shields already taken care of in draining

0 \ mcalc drain-shield
1 create Mdamage 0 ,
2 200 , 400 , 700 , 1000 , 1500 , 4000 ,
3 \ plasma bolt acts like a class 6 missile
4
5 head: mcalc \ damage done by missile
6 t: #class 2* mdamage + è t;
7
8 head: drain-shield \ damage --- !drain the player's shield
9 t: shield-cnt @ swap
10 6 !shd-clss @class - * 5 / \ compute actual drainage
11   - 0 max shield-cnt ! t;
12
13

(rfg22oct85) \ random# to damage area case
(case #)damage
1 is hull-damage
2 is engine-damage
3 is sensor-damage
4 is com-damage
5 is miss-damage
6 is laser-damage
7 is crew-damage
8 is shield-damage
others drop
\ all the routines consume damage amount

0 \ drain-armor
1
2 head: drain-armor \ damage --- ! drain the player's armor/shield
3 t: armor-cnt @ swap
4 6 !arm-clss @class - * 5 / \ compute actual drainage
5   - 0 max armor-cnt !
6 armor-cnt @ 0=
7 if 'ov/damage module 3 #aux ! then t;
8
9
10

(rfg18oct85) \ distribute damage mechanism
(head: #damage \ initial damage --- remainder, actual damage
t: dup 1 swap 1+ rrnd 10 max
   dup >r - 0 max r) t;
: (do-damage)
   shield-cnt @ )flag ?shields-up and
   if drain-shield
   else armor-cnt @
     if drain-armor
     else 10 xnull-pts cè // \ reduced by 10
       3 #aux ! find-resource #>damage \ force damage display
     then
   then ;
0 \ do-damage for a particular missle, to ship      (rfq30oct85)
1 head: ?refresh \ update display only if shields depleted
2 t: shield-cnt @ armor-cnt @ null d= drop ! (always, for now)
3 if refresh-aux then t;
4
5 : do-adamage \ damage --- ; distributed among resources
6 begin ?dup 0= not
7 while #damage (do-damage)
8 repeat #wounded @
9   if .wounded ' (obits) module ' (role) module
10     then ?refresh
11   'Xhull-pts ifld# 0= if end-game then ;
12
13 head: do-aldamage
14 t: alien-lcalc ship)c do-adamage iclose t;

0 \ explode, for missles                (rfq22oct85) \ which missile damage routine to execute    (rfq18oct85)
1
2 head: !mores t: mclass c! mcords d! t;
3
4 head: explode \ color ---
5 t: >mainview 'color
6 mcords wld>scr scr>blt
7 swap 4 + swap
8 xwid>xpix @ 6 min 2 ( 1 ) do 2dup i .circle 2 +ioop 2drop
9 v>display
10 ( )0(font >alpha quit) t;
11
12
13
14
15

head: do-mdamage \ flag --- ; true if player, else alien
t:   if do-pmdamage
      else do-aldamage
      then t;
\ expects x,y,class,origin

0 \ do-mdamage for a particular missle, to ship    (rfq22oct85) \ which laser damage routine to execute    (rfq18oct85)
1
2 head: damage-disp \ color ---
3 t: explode white 'color
4   )display @mclass dup 6 =
5 if drop "PLASMA BOLT".tty
6 else "MISSLE CLASS ".tty .then t;
7
8 head: do-pmdamage
9 t: !mparms ship)c lt-blue explode
10 mcords mcalc do-pdamage iclose ( black explode ) t;
11
12 head: do-aldamage
13 t: !mparms red damage-disp
14 mcalc ship)c do-adamage iclose ( black explode ) t;
15

head: do-ldamage \ flag --- ; true if player, else alien
t:   if do-pmdamage
      else do-aldamage
      then t;
\ expects origin- rest handled in calc routine

: do-damage \ flag --- ; true if missle, else laser
if do-mdamage
else do-ldamage
then ;
( overlay suffix----------DAMAGE----------------------(rgf02oct85)
    dispose
    close-overlay
    133 overlay damage-ov   damage-ov
    forth definitions
    do-damage damage-ov damage-voc do-damage save-overlay ;
    ov-cancel
    : dm ov-cancel damage-ov ;