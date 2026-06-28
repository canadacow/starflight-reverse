0 \ overlay prefix----------COMBAT----------------------
1 \ basic routines
2 \ instance and species variables: VESSEL
3 \ instance and species variables: SHIP
4 \ crew variables
5 \ dist
6 \ delta=xv
7 \ cases to orientations
8 \ conditions: ?attacking, ?start-attacking-hostile
9 \ ?has-missiles ?has-lasers
10 \ ?oh to fire, ?fire laser now
11 \ ?terminated ?go-now ?can-surrender
12 \ ?nothing-happening
13 \ ?stop-attacking ?move-rate>0
14 \ ?range-long
15
16 \ ?in-combat ?p-has/missiles/lasers
17 \ posture stuff
18 \ ?move-rnd-now
19 \ refresh auxiliary screen
20 \ missile record
21 \ missile array
22 \ (.missiles)
23 \ missile DDA
24 \ step-dda showspace
25
26 \ missile utilities- find, install
27 \ missile utilities- find, install
28 \ ?hit
29 \ ?any-hits
30
31 \ ?move-.icon if it is visible
32 \ macros using delta=xy
33 \ find-bomb
34 \ ?plasma, advance
35 \ all-repair for test
36 \ attack simulation
37 \ orient current vessel
38 \ display start
39 \ install-icons, reorient
40 \ init-space-map
41 \ 4:scale 2:lscale
42 \ baap
43 \ dist-test finds greatest distance
44 \ dist-test finds greatest distance
45 \ determine which scale to use
46 \ space-disp
47 \ fire-missle
48 \ fire-laser and execute alien
49 \ flee, approach
50 \ approaching move-randomly
51 exit \ raise-shields, lower-shields
52 exit \ arm-weapons, disarm-weapons
53 \ combat expert
54 \ more rules
55 \ yet more rules
56 \ and yet more rules
57 \ simulation loop
58 \ simulate does it for each creature
59 \ simula wraps the experts up
60 \ simulate does it for each creature
61 \ probe offsets
62 \ compute xy of probe
63 \ check if player has mounted weapons
64 \ find-fuel
65 \ deplete energy for using armaments
66 \ ?empty-tank save-fuel
67 \ compute nav skill dithering
68 \ compute target coordinates, given probe
69 \ fire missile from our side
70 \ fire-laser and execute alien
71 \ pchoose - laser or missle (if got)
72 \ combat-tasks
73 \ tv-untasks
74 \ tv-key
75 \ combat-init
76 \ war
77 \ overlay suffix----------COMBAT----------------------
78 \ module callers for combat
0 ! overlay prefix--------COMBAT----------------------(rfg03oct85) \ instance and species variables: SHIP (rfg13oct85).
29 width !
3 vocabulary combat-voc immediate
4 132 open-overlay
5 combat-voc definitions
6 ( sp0 @ ova ! )
7 1600 trans-allot newt-dp
8
9
10
11
12
13
14
15

\ instance and species variables: SHIP (rfg13oct85).
20 c: sship
sship 17 1 ifield %hull-pts sship 18 1 ifield %armor-clc
sship 19 1 ifield %engine-pts sship 20 1 ifield %engine-clc
sship 21 1 ifield %sensor-pts sship 22 1 ifield %sensor-clc
sship 23 1 ifield %comm-pts sship 24 1 ifield %comm-clc
sship 25 1 ifield %shield-pts sship 26 1 ifield %shield-clc
sship 27 1 ifield %missile-pts sship 28 1 ifield %missile-clc
sship 29 1 ifield %laser-pts sship 30 1 ifield %laser-clc
sship 48 2 ifield shield-cnt sship 69 4 ifield %status
sship 50 2 ifield armor-cnt
sship 73 1 ifield %heading

0 \ basic routines (rfg11oct85) \ crew variables (rfg06oct85)
1 head: >flag t: 0= 0= t; \ insures 0bit set
2
3 head: randX t: 1 100 rrnd t;
4
5 head: ship-coords \ --- x,y
6 t: xabs @ yabs @ t;
7
8 head: ves-coords \ --- x,y \ assume pointed to ci vessel icon
9 t: @ix @iy t;
10
11 head: @xy t: inst-x @ inst-y @ t;
12
13 head: ship>c t: *ship >c+s t;
14
15

2 \ instance and species variables: VESSEL (rfg17oct85) \ dist (rfg25sep85)
1 decimal 25 c: vessel
2
3 vessel 11 1 afield ves-firert
4 vessel 12 2 afield ves-armorpts
5 vessel 14 2 afield ves-shieldpts
6 vessel 18 1 afield ves-missile
7 vessel 19 1 afield ves-laser
8 vessel 20 1 afield ves-plasma
9 vessel 23 4 ifield ves-last-fired
10 vessel 12 1 ifield ves-speed
11 vessel 18 2 ifield ves-armor-hits
12 vessel 20 2 ifield ves-shield-hits
13 vessel 17 1 ifield ves-behave
14 vessel 11 1 ifield ves-heading
15

\ dist
2v: probe \ holds xy of probe point
v: tdist
2v: target
v= ?combat \ not used
v= ?attack
head: dist \ x,y,x1,y1 --- distant
t: rot - dup + >r
    - dup + 0 r> 0 d+ sqrt t;
head: @rclass \ --- resource class
t: c@ 7 and t;
0 \ delta-xy
1 \ x,y are the moving coordinates, x1,y1 are fixed
2
3 : rdit begin -1 2 rrnd ?dup until ;
4
5 : delta-xy \ x,y x1,y1 --- x,y deltax,deltay
6 2over 2over d=
7 if 2drop 0. \ rdit rdit \ force movement in case same points
8 else 2over rot swap - dup
9    if dup abs / then >r
10    - dup
11    if dup abs / then r>
12 then ;
13
14

0 \ cases to orientations
1 head: save-face
2 t: @inst-class 25 = if ves-heading \ vessel orientation
3    else  lheading
4    then c@ t;
5
6 case x=-1
7   ( y= ) -1 is 5  1 is 3  0 is 4  others unravel
8 case x=0
9   ( y= ) -1 is 6  1 is 2  0 is save-face  others unravel
10 case x=1
11   ( y= ) -1 is 7  1 is 1  0 is 0  others unravel
12
13 case kev>orient
14   ( x= ) -1 is x=-1  0 is x=0  1 is x=1 others unravel

0 \ conditions: ?attacking, ?start-attacking-hostile(rfg26sep85)
1 head: ?attacking
2   t: ?attack @ flag
3     a-posture @ 4 > and dup ?attack ! t;
5
6 head: ?start-attacking-hostile
7 t: rand% 20 < t;

\ ?has-missiles ?has-lasers
head: ?has-lasers
t: ves-laser c@ >flag t;
head: ?has-plasma
t: ves-plasma c@ >flag t;
head: ?has-missiles
t: ves-missile c@ >flag ?has-plasma or t;

\ ?ah to fire, ?fire laser now
: sometime :
head: ?fire-miss-now
t: ves-firert c@ 10 * randl < t;
head: ?fire-laser-now
t: ves-firert c@ 5 * randl < t;

\ ?terminated ?go-now ?can-surrender
52 12 1 ifield: csurrender \ can surrender flag
head: ?terminated t: terminated @ >flag t;
head: ?go-now t: rand% 70 < t;
head: ?can-surrender
t: (aoriginator) 1.5@ >c+s csurrender c@ iclose t;
0 \ ?nothing-happening
1 120000. 2c= boredom
2 2v= excite \ time lasttime something happened

4 : ?nothing-happening
5   time d@ boredom excite d@ d+ d) ;

8 : !time
9   time d@ excite d! ;

11 \ talkcount is a global variable, modified by communications
12 \ set to some initial-value, it counts down every time
13 \ external-events executes (i guess)

0 \ ?stop-attacking ?move-rate>0
1 head: ?stop-attacking
3 t: rand% 5 < t;
6 head: ?move-rate>0
7 t: ves-speed c@ >flag t;

0 \ ?range-long
1 l1 c: long-distance   5 c: short-distance
2 3 head: ?range \ distance --- flag ; true if within distance
4 t: >r @xv
5 ship-coords
6 rot - abs r@ < >r
7   - abs r> swap r> < and t;
8 9 head: ?range-long t: long-distance ?range not t;
10 head: ?range-short t: short-distance ?range t;
11 head: ?range-medium t: ?range-long not ?range-short not and t;
12 \ should agree with VISHWNDOW
13 \ may recode to speed access ( keep object on stack)
14 \ rather than space savings

(rfg06oct85)

\ in-combat ?p-has/missiles/lasers
\ : ?in-combat ?combat @ >flag ;
\ ?combat on

head: ?p-has-missiles
t: *ship >c+s %missile-clss @rclass >flag
    %missile-pts c@ >flag and iclose t;

head: ?p-has-lasers
t: *ship >c+s %laser-clss @rclass >flag
    %laser-pts c@ >flag and iclose t;

(posture stuff)

head: ?obsequious t: a-posture c@ 1 = t;
head: ?hostile t:   a-posture c@ 8 = t;
head: ?fight t:     a-posture c@ 16 = t;

\ a-posture is a global, handled by communications
0 \ ?move-rnd-now
1 v: toggler toggler off
2
3 head: ?move-rnd-now
4 t: rand% 30 (
5   if toggler -1 toggle then
6     toggler @ t;
7
8 \ flips bit occasionally

(rfg06oct85) \ missile array
create marray maxmis l+ missize * allot \ Missile array
\ the right way would be with linked lists, ...
\ must use save-overlay for this to work
\ maybe put missile stuff in separate overlay, for tasker speed

head: mclr
t: marray maxmis missize * 0 fill t; mclr

: >m \ missile# ---; sets MISSILE
missize * marray + missile ;

: mcoords currx @ curry @ ;
: mdest destx @ desty @ ;

0 \ refresh auxiliary screen
1 ' ovdbars c: #ov/damage
2 ' ov/status c: #ov/status
3 ' nop c: #nop
4
6 case #aux>module
7   1 is #ov/status 3 is #ov/damage others #nop
8
9 : refresh-aux #aux @ #aux>module module ;

(rfg06oct85) \ (.missiles)
head: 2dot t: ." ." t;
head: 4dot t: >2font ." ." >1font t;
head: 8dot t: currx @ 2 mod if ." +" else ." *" then t;

case scale>miss
2 is 2dot 4 is 4dot 8 is 8dot others nop

: (.missiles)
white !color maxmis 0 do i >m @mclass \
    if mcoords wld>scr scr>bit
        swap 4 + swap pos.
        xwid>xpix @ scale>miss
    then loop ;

0 \ missile record
1 v= missile \ holds address of current missle record
2 10 c= maxmis 22 c: missize
3 1 c: #player 0 c: #alien
4 head: misf
5   t: create c, ( c: ? )
6     does> c@ missile @ + t; \ returns address in MARRAY
7
8 0 misf currx 4 misf curry \ current location,
9 8 misf destx 10 misf desty \ destination
10 12 misf morig \ originator 1 =Player, 0=Alien
11 13 misf mclass \ holds weapon class
12 14 misf deltax 18 misf deltay \ increment for dda
13
14 : Emclass mclass c@ 15 and ;
0 \ step-dda showspace
1
2 head: step-dda
3 t: curry d@ deltay d@ d+ curry d!
4 currx d@ deltax d@ d+ currx d! t;
5
6 ; showspace
7 )mainview dark (.missiles)
8 .local-icons )display )display ;
9 \ should reposition near beginning of file, then substitute

\ missile utilities- find, install                (rfg1oct85)
head: minstall \ sourcex,y,destx,y,owner.class ---
t: #missiles @ maxmis < \ locked out at higher level by ?fire-now
if 0, mfind missle ! mclass c! morig c!
    desty ! destx ! curry ! currx !
    set-dda ! #missles +! ( INSTALL DDA PARMs HERE )
else 2drop 2drop 2drop
then t; \ sets MISSLE if space found
\ might need success flag

head: mdelete \ --- \ remove MISSLE from array, fails if not in
    t: missle @ missile 0 fill
-! #missles +! -! #explode +! t;

\ ?hit                                              (rfg22oct85)
: ?hit \ --- flag \ true if hit goal, aliens can't hit self
mcoords                        \ missile location
!local @ ?icons-at dup         \ any icons at missile location
if 0 over >r swap             \ n,n,0,count
    0 do swap point)icon       \ examine each icon ( extra work)
        morig #alien =
            if eid 27 35 within \ is icon our ship?
                if drop 1 then \ success!
                else drop 1     \ our missile, can't hit us (oh?)
            then
                loop r >flag and \ merge with icons-at test
        then ;
\ doesn't check for class 0 missiles,
\ done in find-bomb and ?any-hits

0 \ missile utilities- find, install                (rfg1oct85)
1 v: #missles \ can we create more missiles? Max of 9
2 #missles off
3
4 v: #explode \ # of explosions this iteration
5 #explode off
6 \ clear after servicing explosion
7
8 head: mfind \ x,y --- addr ! 0,0=empty slot, or currentx
9 t: missle @ r> \ save during search
10 maxmis 0
11 do i >m 2dup mcoords d=
12 if leave then loop 2drop \ coordinates
13 missle @ r> missle ! t; \ leaves addr in missile array

\ ?any-hits                                         (rfg22oct85)
head: ?any-hits \ check display, see if any collisions
t: maxmis 0 do i !m @eclass \ if any missile in slot
if mcoords ?invis 0= \ off screen
    if mdelete ! #explode +! \ mdelete does -!
    else ?hit
        if 1 #explode +! then \ record for later processing
    then
then loop t;
\ alien missiles always on target?
\ find-bomb

: find-bomb \ --- flag! true if one ready; sets MISSLE
#explode @ yr #explode off
maxmis 0 do i )m #aclass
    if ?hit
        if leave then
            then
                loop r) #explode ; ; \ use only if certain l exists

\ ?move-.icon if it is visible
head: reorg \ force reorganization of iconlist
2 t: -5000 dup anchor 2! orglist t;
3
4 head: ?move-.icon \ move only visible icons
5 t: xormode @ xormode off
6 ci ?icon=addr drop \ assume in list
7 point>icon
8 @xy !iv !ix \ copy from object to icon
9 reorg showspace xormode ! t;

\ ?plasma, advance
head: ?plasma \ called if plasma bolt has to follow ship
t: #aclass 6 =
    if ship-coords swap destx d! set-dda then t;
\ resets line variables to track our ship

: advance
maxmis 0 do i )m mclass c@
    if ?plasma step-dda
        then loop ;

\ macros using delta-xy
head: (movet) \ x,y xl,yi --- i move xy towards xli!
3 t: delta-xy rot + inst-y ! + inst-x ! t;
4
5 head: (movea) \ xy,xlyl --- away
6 t: delta-xy negate rot + inst-y ! negate + inst-x ! t;
7
8
9 \ seem to be reversed ??

\ all-repair for test
head: heal-crew
t: #assign-crew )c+s inst-y 2+
    dup 18 + swap do
        i 1.5@ )c+s 100 "vit c! iclose
    3+loop navigator 1.5@ )c+s 190 "nav c! iclose iclose t;

head: restore-shield t: 2000 shield-cnt ! 2000 armor-cnt ! t;

: repair-all
ship)c restore-shield heal-crew
100 dup %hull-pts c! dup %engine-pts c!
    dup %sensor-pts c! dup %comm-pts c!
    dup %missile-pts c! dup %laser-pts c!
    %shield-pts c! iclose ;
0 \ attack simulation
1
2 : do.missles
3 advance ?any-hits #explode @ ?dup
4 if 0 do find-bomb
5   mcoords @class ?dup 0=
6   if >alpha >ofont
7     missile @ narray - missize / ." MISSLE# ". quit
8     then
9       morig c@ !
10       ' do-damage module adelete showspace
11   loop then ;
12
13
14

(rfg22oct85) \ install-icons, reorient
: install-icons \ becomes no-op when finished testing (encounter) 1.50 )c+s iopen
  'iconbox module cdrop iclose
  #ship ?icon=laudr
  if drop
    else #ship )c+s 'icon-parm module +icon iclose
  then ;
head: reorient \ ship reflects current orientation
t) iindex @ )r
#ship ?icon=addr drop point>icon
#heading c@ 27 + !id
r) iindex ! showspace t;

0 \ orient current vessel
1
2 head: ?patch \ dx,dv --- flag! true if need to flip orientation
3 t: 2dup or ( neither value is 0 )
4 if / 0) else 2drop 0 then t;
5
6 head: ves-orient \ oldx,y --- ! reorients icon
7 t: einst-species 25 = not \ debris check
8 if @ev @ 2swap delta-xv \ current location
9   2swap 2drop 2dup
10   key>orient rot rot
11   ?patch if 4 + 8 mod then
12   dup ves-heading c!
13   35 + !id
14 then t; \ call before ?move-.icon

(rfj13oct85). (riglloct85) \ init-space-map
init-space-map
0. xildest ! yildest !
>iconfont
B dup xwid:xpix ! ywid:ypix !
1 dup xwid:xpix 2+ ! ywid:ypix 2+ !
vismap ;

0 \ display start
1
2 head: orient>ship \ set orientation for attacking
3 t: ship-coords ves-orient
4 ves-heading c@ 4 + B mod dup ves-heading c!
5 35 + !id t;
6
7 head: vismap \ sets up x,yvis
8 t: xabs @ 18 - xvis !
9   yabs @ 30 - yvis ! t;
10 \ xvis @ 14 +
11 \ yvis @ 22 +
12 \ xvis @ 22 +
13 \ yvis @ 41 + !viswindow t;
14

(rfg26sep85) \ 4:1scale 2:1scale
(rfg01oct85)
head: 4:1scale
t: vismap >2iconfont
2 dup xildest ! yildest !
4 dup xwid:xpix ! ywid:ypix !
1 dup xwid:xpix 2+ ! ywid:ypix 2+ !
xvis @ 10 + yvis @ 15 + xvis @ 26 + yvis @ 43 + !viswindow t;

head: 2:1scale
t: vismap >3iconfont
1 dup xildest ! yildest !
2 dup xwid:xpix ! ywid:ypix !
1 dup xwid:xpix 2+ ! ywid:ypix 2+ !
xvis @ yvis @ xvis @ 34 + yvis @ 58 + !viswindow t;
0 \ Bmap
1
2 head: 8:1scale
3 t: vismap >iconfont
4 0, xildest ! yildest !
5 B dup xwldxpix ! ywld:ypix !
6 1 dup xwldxpix 2+ ! ywld:ypix 2+ !
7 xvis @ 14 + \ left edge
8 yvis @ 22 + \ bottom
9 xvis @ 22 + \ right edge
10 yvis @ 41 + 'viswindow t; \ top
11
12
13
14
15

(rfg01oct85) \ determine which scale to use
\ head: getnf t: nearest # farthest # t;
(rfg13oct85).
: set-scale
{ getnf } near-far
farthest # dup 5 <
if drop B:1scale
else 5 0 within ( i guess)
    if 4:1scale
    else 2:1scale
then
then ( getnf d= not ) 1
if showspace then ; \ change display only if change in
    \ near/far setting

0 \ dist-test finds greatest distance
1 v= farthest \ largest coordinate gap
2 v= nearest \ closest coordinate gap
3
4 head: (close)
5 t: xabs @ 8ix - abs
6 yabs @ 8iy - abs min \ largest of two coordinates
7 nearest @ min nearest ! t; \ lowest of stored value and coord
8
9 head: (farth)
10 t: xabs @ 8ix - abs
11 yabs @ 8iy - abs max \ largest of two coordinates
12 farthest @ max farthest ! t;
13
14
15

(rfg02oct85) \ space-disp
(rfg13oct85).
: set-orientations
ilocal @ 0 do ; point>icon eid 35 44 within
if eil wih >crs
    ship-coords ves-orient iclose
then loop ;
\ for every ship except ours, set orientation
: space-disp \ sets up space display, assume console in place
\ dclipset
\ init-iconlist init-space-map
( 75 locradius ! install-icons ) reorg
( set-orientations ) set-scale ;
\ showspace ;

0 \ dist-test finds greatest distance
1
2 head: near-far \ set variables for scale and probing
3 t: farthest off 1000 nearest ! \ nothing this far away
4 ilocal @ 0 do
5 i point>icon eid 35 44 within \ is it a vessel?
6 if (close) (farth)
7 then loop t;
8
9
10
11
12
13
14
15

(rfg22oct85) \ fire-missile
(rfg17oct85)
head: dispoff
t: 68 + swap 8 + swap t; \ ugh, not scale dependant
: dooff wid>scr dispoff scr>bit ;
: afire-missile \ from alien to player's ship
ves-coords ship-coords #alien
minst-species 17 =
    if 6
    else ves-missile c#
    then minstall step-dda
3 ves-behave c! ?attack on
orient>ship time ;
0 \ fire-laser and execute alien (rfg1loct85) exit \ raise-shields, lower-shields
1 : draw-laser \ x,y,x1,y1,color ---; draws in display
2 )display !color dooff 2swap dooff lline ;
3
4 : afire-laser
5 ves-laser cê
6 if ves-coords ship-coords red draw-laser
7 * LASER CLASS * white !color .tty
8 ves-laser cê .
9 #alien 0 * do-damage module
10 refresh-aux 3 ves-behave c! ?attack on
11 orient>ship !time
12 then ;
13
14

0 \ flee, approach (rfg13oct85). exit \ arm-weapons, disarm-weapons
1 : coordset ves-coords ship-coords ;
2
3 : move-away
4 coordset (movea) 4 ves-behave c!
5 ves-coords ves-orient ?move-.icon ; \ flee
6
7 : move-towards \ assumes vessel on c-stack
8 coordset (movet) 3 ves-behave c!
9 ves-coords ves-orient ?move-.icon ;
10
11
12
13
14

0 \ >approaching move-randomly
1 head: dit \ --- dither
3 t: begin -l 2 rrnd ?dup until t;
4
5 head: ?approaching
6 t: ves-behave cê 3 = t;
7
8 head: move-randomly
9 t: inst-x @ dit + inst-x !
10 inst-y @ dit + inst-y !
11 ves-coords ves-orient ?move-.icon t;
12
13
14

\ combat expert (rfg27sep85)
19 27 expert <combat>
rule: ?attacking false
    ?restart-attacking-hostile true ?hostile true
    ?has-missiles true --> afire-missile

rule: ?attacking false ?fight true
    ?has-missiles true --> afire-missile

rule: ?attacking true ?has-missiles true
    ?fire-miss-now true --> afire-missile
0 \ more rules
1
2 rule: ?attacking false
3   ?start-attacking-hostile true ?hostile true
4   ?has-missiles false ?has-lasers true
5   ?range-short true --> afire-laser

7 rule: ?attacking false ?fight true
8   ?has-missiles false ?has-lasers true
9   ?range-short true --> afire-laser

0 \ yet more rules
1
2 rule: ?attacking true ?has-lasers true
3   ?fire-miss-now false
4   ?fire-laser-now true ?range-short true
5   --> afire-laser

7 rule: ?hostile false ?obsequious false
8   ?terminated true ?go-now true
9   ?move-rate>0 true --> move-away

11 rule: ?obsequious true ?can-surrender false
12   ?move-rate>0 true --> move-away

0 \ and yet more rules
1
2 rule: ?nothing-happening true
3   ?move-rate>0 true --> move-away

5 rule: ?move-rate>0 true ?obsequious false
6   ?range-long true --> move-towards

8 rule: ?move-rate>0 true ?obsequious false
9   ?range-medium true ?has-lasers true
10  ?has-missiles false --> move-towards

12 rule: ?move-rate>0 true ?approaching false
13  ?move-rnd-now true --> move-randomly

(rfg26sep85) \ simulation loop
exit
works like this, i think.
every time through the loop, one of the alien vessels executes its behavior. Then, all the missile and laser objects are updated

(rfg26sep85) \ simulate does it for each creature (rfg01oct85)
v=^ves \ icon# of current vessel for behaving
^ves off
: this-vessel \ { --- current creature} for task
^ves @ point);icon @i1 eih )c+s ;
head: lst-vessel t; ^ves off t;

(rfg23sep85) \ simula wraps the experts up (rfg12oct85)
head: (combat)
t: ' (combat) distract <combat> drop t:
: fix-ashield \ { vessel --- vessel } | charge up shield
ves-shield-hits @ ves-shieldpts @ <
if 5 ves-shieldpts +! then ;

: fix-psshield
shield-cnt @
shield-cla @rclass \ now depends on shield class
shield-pts c@ 5 * * < \ and generating capability
if 10 shield-cnt +! then ;
0 \ simulate does it for each creature
1
2 : combat
3 ilocal @ i > \ ?anybody to behave
4 if this-vessel @id 35 43 within \ not debris
5   if (combat) fix-ashield
6   else @id 27 35 within \ our ship?
7     if fix-pshield then
8       then iclose \ the displayed object
9       ^ves @ i+ ilocal @ mod ^ves ! \ wrap to 0 if at end
10      do.missiles near-far set-scale
11 then ;
12
13
14

(rfg04nov85). \ check if player has mounted weapons (rfg13oct85).
: ?weap-armed
\status c@ i and ;

0 \ probe offsets
1
2 transient
3 : d, here 4 allot d' ;
4 resident
5
6 create orient>octant \ offsets for probe
7 1 0 d, 1 l d, 0 l d, -1 l d,
8 -1 0 d, -1 -l d, 0 -l d, 1 -l d,
9
10
11
12
13
14
15

(rfg02oct85) \ find-fuel (rig12oct85)
: find-fuel \ { --- endurium } \ inside starship hold
*starship-hold >c+s iopen
11 10 ifind drop iopen \ assume elements box
26 06 ifind drop ; \ also ASSUME some endurium

0 \ compute xy of probe
1
2 : set-probe \ { ship --- ship } ; set xy of probe
3   farthest @ nearest @ + 2/ \ average distance
4   Xheading c@ 4* orient>octant + d@
5   r> over + xabs @ +
6   r> rot * yabs @ + probe d! ;
7 exit
8 : show-probe
9   probe d@ wld>scr swap 4 + swap 70 +
10  >display white 'color 4 .circle ;

(rfg03oct85) \ delete energy for using armaments (rig12oct85)
2v= #fuel \ hundredths of units of endurium
null #fuel d!

: read-fuel
find-fuel inst-atv @ 10 m+ #fuel d!
cdrop cdrop iclose ;

: dec-fuel \ amount --- ! to subtract from #fuel
#fuel d@ rot 0 d-
2dup null d( if 2drop 0. then
#fuel d! ;
\ read from hold when combat activated
\ TESTED
0 \ ?empty-tank save-fuel
1
2 : ?empty-tank \ --- flag ! true if no fuel left
3 #fuel dê d0= ;
4
5 : save-fuel \ restore to ship endurium stash
6 #fuel dê 10 u/mod \ ASSUME no overflow lost!!
7 swap 5 > if !t then
8 find-fuel inst-oty '
9 iclose iclose iclose ;
10
11 \ check for 0= while running, and restore when finished
12
13

(rfql2oct85) \ fire missile from our side (rfql2oct85)
: pfire-missile
    ( ignore ready-to-fire test and existence test )
    ship-coords
    dither-target
    #player
    %missile-cla @rclass ( cê 7 and ) minstall
    step-dda \ get away from ship
    5 dec-fuel ;

0 \ compute nav skill dithering (rfql2oct85) \ fire-laser and execute alien (rfq09oct85)
1 2v= dttmp \ dither temps
2
3 : ndither \ navskill --- +/- 5 points
4   0 250 rot
5   - rrnd 50 /
6   0 2 rrnd if negate then ;
7
8 : dither-target \ --- x,ydither for missile to go off
9 *assign-crew X+c navigator 1.58
10 >cs= 'nav cê >r ( 0 to 250 )
11 target 20 rê ndither dup abs dttmp ! + swap
12     r) ndither dup abs dttmp 2+ ! + swap
13 cdrop iclose 2dup wid>scr probe d! ( show-probe );
14 \ why is wid>scr there :: MAYBE BUG??

(rfql2oct85) \ fire-laser
ship-coords dither-target 2dup target d'
lt-blue draw-laser
target dê #player 0 ' do-damage module
1 dec-fuel ;

0 \ compute target coordinates, given probe (rfq03oct85) \ pchoose - laser or missile ( if got ) (rfq13oct85).
1
2 : find-target
3 10000 tdist !
4 ilocal # dup 1 >
5 if 0 do i point>icon @id 35 44 within \ a vessel
6     if probe dê ves-coords dist
7         dup tdist ê <
8         if tdist ! ves-coords target d!
9         else drop
10     then then loop
11 else drop
12 then ;
13
14

(rfql3oct85). \ pfire \ some sort of armament
?empty-tank not
if ?weap-armed
    if set-probe find-target
        ship-coords target dê dist 7 (
            ?p-has-lasers and
                if pfire-laser
                    else ?p-has-missiles \ + time out check ?
                        if pfire-missile
                            else white "color " WEAPON NOT AVAILABLE ".tty
                            then then
                        else white "color " WEAPONS NOT ARMED ".tty then
                    else red "color " OUT OF FUEL! ".tty
                then ;
0 \ combat-tasks
1 : all-experts 'cew @ execute combat ;
2
3 : combat-tasks \ install vectors for tasker
4 ?ship-repair 'vehicle-cycle ! ' mrepair 'repair !
5 nop '.vehicle-status ! \ vehicle update, every hour
6 nop 'death ! \ executes when there is a death
7 all-experts 'external-events ! \ lifeform simulation goes here
8 nop 'ending ! \ KLUDGE for testing endgame=no fuel
9 ?appoint 'crew-cycle ! 0. lastappoint 2!
10 nop '.vital-signs ! ' heal 'treatment ! ?heal on
11 \ nop '.date ! \ date in auxwindow
12 time-passing on ; \ activate these routines

(rfg22oct85) \ combat-init
: combat-init
\mainview dark )display
' (.missiles) ).background !
lst-vessel
'(role) module
combat-tasks (time
read-fuel )ship )cs
armor-cnt @ 0=
space-disp )!font
if ' ov/damage module 3 else I then
#aux ! refresh-aux
showspace ;

0 \ tv-untasks
1
2 : combat-untasks \ remove vectors for tasker
3 ?ship-repair vehicle-cycle ! ' mrepair 'repair !
4 nop '.vehicle-status ! \ vehicle update, every hour
5 obits 'death !
6 CEX+WAX 'external-events ! \ lifeform simulation went here
7 ?appoint 'crew-cycle !
8 nop '.vital-signs ! ' heal 'treatment !
9 'nop '.date !
10 save-fuel ?attack off
11 iclose ; \ the ship

(rfg22oct85) \ war
: war
context-id# @ 4 =
if ' combat-untasks ' combat-key ' combat-init dotasks
else beep then ;
: clear-combat
mclr #missiles off #explode off ;

0 \ tv-key
1 decimal
2 : ?maneuver \ --- flag ! true if space bar hit
3 lkey @ 13 = ;
4
5 : combat-key \ key --- !terrain vehicle console interaction
6 (xyscan) kev/orient
7 Xheading c! reorient
8 ?trig ?maneuver not and
9 if pfire then showspace
10 ?maneuver if (0= then ; \ leave tasker

(rfg30oct85) { overlay suffix----------COMBAT------------------------(rfg28oct85)
dispose close-overlay
132 overlay combat-ov combat-ov
forth definitions
: (war) combat-voc combat-ov war save-overlay ;
: fixup combat-voc combat-ov repair-all ;
: (comb) combat-voc combat-ov #ship )cs combat
iclose save-overlay ;
: cscale combat-voc combat-ov set-scale ;
: cc combat-voc combat-ov clear-combat ;
\ call when leaving encounter
module callers for combat (rfg28oct85)

ov-cancel
combat ' (comb) module ;
war ' (war) module ;
cb ov-cancel combat-ov ;
' combat 'wax !    'war 'combat !
>w >lores dark ship-console war ;