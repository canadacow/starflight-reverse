0 (AFIELDS VESSEL
1 (Sec Compiler: Constants
2 (AFIELDS VESSEL
3 (AFIELDS VESSEL
4 (AFIELDS VESSEL
5 SPECIES: 1    PERSONALITY: SPEMIN
6 SPECIES: 2    PERSONALITY: SPEMIN
7 SPECIES: 3    PERSONALITY: SPEMIN
8 SPECIES: 4    PERSONALITY: MECHAN
9 SPECIES: 5    PERSONALITY: ELOMAN
10 SPECIES: 6   PERSONALITY: ELOMAN
11 SPECIES: 7   PERSONALITY: ELOMAN
12 SPECIES: 8   PERSONALITY: THRYNN
13 SPECIES: 9   PERSONALITY: THRYNN
14 SPECIES: 10  PERSONALITY: THRYNN
15 SPECIES: 11  PERSONALITY: VELOX
16 SPECIES: 12  PERSONALITY: VELOX
17 SPECIES: 13  PERSONALITY: VELOX
18 SPECIES: 14  PERSONALITY: GAZURTOID
19 SPECIES: 15  PERSONALITY: GAZURTOID
20 SPECIES: 16  PERSONALITY: UHLEX
21 SPECIES: 17  PERSONALITY: UHLEX
22 SPECIES: 18  PERSONALITY: VELOX-PROBE
23 SPECIES: 19  PERSONALITY: NOMAD
24 SPECIES: 20  PERSONALITY: MYSTERION
25 SPECIES: 21  PERSONALITY: ENTERPRISE
26 SPECIES: 22  PERSONALITY: MINSTREL
27 SPECIES: 23  PERSONALITY: DERELICT
28 SPECIES: 24  PERSONALITY: STARPORT
0 (AFIELDS VESSEL
1
2 25 0 1 AFIELD VES-PERSONALITY 25 1 3 AFIELD VES-BLT : NEXT-NUMBER ( -- ) BL WORD NUMBER DROP ;
3 25 4 1 AFIELD VES-CLASS 25 5 1 AFIELD VES-POWER : NEXT-WORD ( -- ) [COMPILE] ' EXECUTE ;
4 25 6 1 AFIELD VES-ACCEL 25 7 2 AFIELD VES-MASS
5 25 9 2 AFIELD VES-MTEMP 25 11 1 AFIELD VES-FIRERT : PERSONALITY: NEXT-WORD VES-PERSONALITY C! ;
6 25 12 2 AFIELD VES-ARMORTS 25 14 2 AFIELD VES-SHIELDPTS : BLT: ;
7 25 16 1 AFIELD VES-?MISSILEHITS 25 17 1 AFIELD VES-?LASERHITS : CLASS: NEXT-WORD VES-CLASS C! ;
8 25 18 1 AFIELD VES-LASER 25 19 1 AFIELD VES-MISSILE : POWER: NEXT-NUMBER VES-POWER C! ;
9 25 20 1 AFIELD VES-PLASMA 25 21 1 AFIELD VES-ELEMENT1 : ACCELERATION: NEXT-NUMBER VES-ACCEL C! ;
10 25 22 1 AFIELD VES-ELEMENT2 25 23 1 AFIELD VES-ELEMENT3 : MASS: NEXT-NUMBER VES-MASS ! ;
11 25 24 1 AFIELD VES-DEBRIS1 25 25 1 AFIELD VES-DEBRIS1 : MAX-TEMP: NEXT-NUMBER VES-MTEMP ! ;
12 25 26 1 AFIELD VES-DEBRIS2 25 27 1 AFIELD VES-DEBRIS3 : FIRING-RATE: NEXT-NUMBER VES-FIRERT C! ;
13 25 28 1 AFIELD VES-DIRECTIONAL 25 29 42 AFIELD VES-READINGS : ARMOR-POINTS: NEXT-NUMBER VES-ARMORTS ! ;
14
15

) (AFIELDS VESSEL
1
2 25 0 1 AFIELD VES-PERSONALITY 25 1 3 AFIELD VES-BLT : NEXT-NUMBER ( -- ) BL WORD NUMBER DROP ;
3 25 4 1 AFIELD VES-CLASS 25 5 1 AFIELD VES-POWER : NEXT-WORD ( -- ) [COMPILE] ' EXECUTE ;
4 25 6 1 AFIELD VES-ACCEL 25 7 2 AFIELD VES-MASS
5 25 9 2 AFIELD VES-MTEMP 25 11 1 AFIELD VES-FIRERT : PERSONALITY: NEXT-WORD VES-PERSONALITY C! ;
6 25 12 2 AFIELD VES-ARMORTS 25 14 2 AFIELD VES-SHIELDPTS : BLT: ;
7 25 16 1 AFIELD VES-?MISSILEHITS 25 17 1 AFIELD VES-?LASERHITS : CLASS: NEXT-WORD VES-CLASS C! ;
8 25 18 1 AFIELD VES-LASER 25 19 1 AFIELD VES-MISSILE : POWER: NEXT-NUMBER VES-POWER C! ;
9 25 20 1 AFIELD VES-PLASMA 25 21 1 AFIELD VES-ELEMENT1 : ACCELERATION: NEXT-NUMBER VES-ACCEL C! ;
10 25 22 1 AFIELD VES-ELEMENT2 25 23 1 AFIELD VES-ELEMENT3 : MASS: NEXT-NUMBER VES-MASS ! ;
11 25 24 1 AFIELD VES-DEBRIS1 25 25 1 AFIELD VES-DEBRIS1 : MAX-TEMP: NEXT-NUMBER VES-MTEMP ! ;
12 25 26 1 AFIELD VES-DEBRIS2 25 27 1 AFIELD VES-DEBRIS3 : FIRING-RATE: NEXT-NUMBER VES-FIRERT C! ;
13 25 28 1 AFIELD VES-DIRECTIONAL 25 29 42 AFIELD VES-READINGS : ARMOR-POINTS: NEXT-NUMBER VES-ARMORTS ! ;
14
15

0 (Sec Compiler: Constants
1 1 C= ELOWAN 2 C= GAZUROID
2 3 C= MECHAN 4 C= MYSTERION
3 5 C= NOMAD 6 C= SPENIN
4 7 C= THRYNN 8 C= VELOX
5 9 C= UHLEK 10 C= VELOX-PROBE
6 11 C= MINSTREL 12 C= CAPTAIN
7 13 C= SCIENCE-OFFICER 14 C= NAVIGATOR
8 15 C= ENGINEER 16 C= COMMUNICATIONS-OFFICER
9 17 C= DOCTOR 18 C= ENTERPRISE
10 19 C= DERELICT 20 C= STARPORT
11
12 0 C= UNDEFINED 1 C= TRANSPORT 2 C= SCOUT 3 C= WARSHIP
13 0 C= FALSE 1 C= TRUE
14
15

) (AFIELDS VESSEL
1
2 25 0 1 AFIELD VES-PERSONALITY 25 1 3 AFIELD VES-BLT : NEXT-NUMBER ( -- ) BL WORD NUMBER DROP ;
3 25 4 1 AFIELD VES-CLASS 25 5 1 AFIELD VES-POWER : NEXT-WORD ( -- ) [COMPILE] ' EXECUTE ;
4 25 6 1 AFIELD VES-ACCEL 25 7 2 AFIELD VES-MASS
5 25 9 2 AFIELD VES-MTEMP 25 11 1 AFIELD VES-FIRERT : PERSONALITY: NEXT-WORD VES-PERSONALITY C! ;
6 25 12 2 AFIELD VES-ARMORTS 25 14 2 AFIELD VES-SHIELDPTS : BLT: ;
7 25 16 1 AFIELD VES-?MISSILEHITS 25 17 1 AFIELD VES-?LASERHITS : CLASS: NEXT-WORD VES-CLASS C! ;
8 25 18 1 AFIELD VES-LASER 25 19 1 AFIELD VES-MISSILE : POWER: NEXT-NUMBER VES-POWER C! ;
9 25 20 1 AFIELD VES-PLASMA 25 21 1 AFIELD VES-ELEMENT1 : ACCELERATION: NEXT-NUMBER VES-ACCEL C! ;
10 25 22 1 AFIELD VES-ELEMENT2 25 23 1 AFIELD VES-ELEMENT3 : MASS: NEXT-NUMBER VES-MASS ! ;
11 25 24 1 AFIELD VES-DEBRIS1 25 25 1 AFIELD VES-DEBRIS1 : MAX-TEMP: NEXT-NUMBER VES-MTEMP ! ;
12 25 26 1 AFIELD VES-DEBRIS2 25 27 1 AFIELD VES-DEBRIS3 : FIRING-RATE: NEXT-NUMBER VES-FIRERT C! ;
13 25 28 1 AFIELD VES-DIRECTIONAL 25 29 42 AFIELD VES-READINGS : ARMOR-POINTS: NEXT-NUMBER VES-ARMORTS ! ;
14
15

SPECIES: 1
PERSONALITY: SPENIN
CLASS: TRANSPORT
ACCELERATION: 1
SHIELD-POINTS: 0
ARMOR-POINTS: 200
MISSILE-CLASS: 0
Laser-Class: 0
MAX-TEMP: 1500
ENDURIUM: 3
ELEMENT1: lead
ELEMENT2: iron
ELEMENT3: cobalt
DEBRIS1: 11
DEBRIS2: 7
DEBRIS3: 2
POWER: 0
BLT: ( n/a )
DIRECTIONAL: TRUE
( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )
READINGS: 1 1 11 13 2 0
1 1 36 11 2 0
1 1 4 35 2 0
0 1 30 28 4 0
-1 0 0 0 0 0
-1 0 0 0 0 0
-1 0 0 0 0 0
<table>
  <tr>
    <th>0 SPECIES: 2</th>
    <th>PERSONALITY: SPEMIN</th>
    <th>SPECIES: 5</th>
    <th>PERSONALITY: ELOWAN</th>
  </tr>
  <tr>
    <td>1 CLASS: SCOUT</td>
    <td>ACCELERATION: 3</td>
    <td>CLASS: TRANSPORT</td>
    <td>ACCELERATION: 9</td>
  </tr>
  <tr>
    <td>2 SHIELD-POINTS: 0</td>
    <td>ARMOR-POINTS: 500</td>
    <td>SHIELD-POINTS: 600</td>
    <td>ARMOR-POINTS: 10</td>
  </tr>
  <tr>
    <td>3 MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 2</td>
    <td>MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 0</td>
  </tr>
  <tr>
    <td>4 MAX-TEMP: 1500</td>
    <td>ENDURUM: 1</td>
    <td>MAX-TEMP: 2200</td>
    <td>ENDURUM: 3</td>
  </tr>
  <tr>
    <td>5 ELEMENT1: lead</td>
    <td>ELEMENT2: iron</td>
    <td>ELEMENT1: nickel</td>
    <td>ELEMENT2: molybdenum ELEMENT3: plutonium</td>
  </tr>
  <tr>
    <td>6 DEBRIS1: 6</td>
    <td>DEBRIS2: 4</td>
    <td>DEBRIS1: 5</td>
    <td>DEBRIS2: 3 DEBRIS3: 2</td>
  </tr>
  <tr>
    <td>7 POWER: 5</td>
    <td>BLT: ( n/a ) DIRECTIONAL: TRUE</td>
    <td>POWER: 0</td>
    <td>BLT: ( n/a ) DIRECTIONAL: TRUE</td>
  </tr>
  <tr>
    <td>8 ( ?life ) ( ?circle ) ( x/ctr ) ( v/ctr ) ( x/r ) ( v )</td>
    <td></td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( v/ctr ) ( x/r ) ( v )</td>
    <td></td>
  </tr>
  <tr>
    <td>9 READINGS: 1</td>
    <td>1 14 27 4 0</td>
    <td>READINGS: 1</td>
    <td>0 14 20 17 19</td>
  </tr>
  <tr>
    <td>10 0 1 28 27 4 0</td>
    <td></td>
    <td>1 0 10 27 17 26</td>
    <td></td>
  </tr>
  <tr>
    <td>11 -1 0 0 0 0 0</td>
    <td></td>
    <td>1 0 5 34 17 33</td>
    <td></td>
  </tr>
  <tr>
    <td>12 -1 0 0 0 0 0</td>
    <td></td>
    <td>0 0 23 11 35 16</td>
    <td></td>
  </tr>
  <tr>
    <td>13 -1 0 0 0 0 0</td>
    <td></td>
    <td>0 0 16 44 28 43</td>
    <td></td>
  </tr>
  <tr>
    <td>14 -1 0 0 0 0 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>15 -1 0 0 0 0 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>0 SPECIES: 3</th>
    <th>PERSONALITY: SPEMIN</th>
    <th>SPECIES: 6</th>
    <th>PERSONALITY: ELOWAN</th>
  </tr>
  <tr>
    <td>1 CLASS: WARSHIP</td>
    <td>ACCELERATION: 5</td>
    <td>CLASS: SCOUT</td>
    <td>ACCELERATION: 18</td>
  </tr>
  <tr>
    <td>2 SHIELD-POINTS: 0</td>
    <td>ARMOR-POINTS: 1000</td>
    <td>SHIELD-POINTS: 800</td>
    <td>ARMOR-POINTS: 10</td>
  </tr>
  <tr>
    <td>3 MISSILE-CLASS: 1</td>
    <td>LASER-CLASS: 2</td>
    <td>MISSILE-CLASS: 2</td>
    <td>LASER-CLASS: 0</td>
  </tr>
  <tr>
    <td>4 MAX-TEMP: 1500</td>
    <td>ENDURUM: 5</td>
    <td>MAX-TEMP: 2200</td>
    <td>ENDURUM: 1</td>
  </tr>
  <tr>
    <td>5 ELEMENT1: lead</td>
    <td>ELEMENT2: iron</td>
    <td>ELEMENT1: nickel</td>
    <td>ELEMENT2: molybdenum ELEMENT3: plutonium</td>
  </tr>
  <tr>
    <td>6 DEBRIS1: 10</td>
    <td>DEBRIS2: 7</td>
    <td>DEBRIS1: 2</td>
    <td>DEBRIS2: 1 DEBRIS3: 1</td>
  </tr>
  <tr>
    <td>7 POWER: 10</td>
    <td>BLT: ( n/a ) DIRECTIONAL: TRUE</td>
    <td>POWER: 5</td>
    <td>BLT: ( n/a ) DIRECTIONAL: TRUE</td>
  </tr>
  <tr>
    <td>8 ( ?life ) ( ?circle ) ( x/ctr ) ( v/ctr ) ( x/r ) ( v )</td>
    <td></td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( v/ctr ) ( x/r ) ( v )</td>
    <td></td>
  </tr>
  <tr>
    <td>9 READINGS: 1</td>
    <td>1 21 5 2 0</td>
    <td>READINGS: 1</td>
    <td>0 6 32 17 30</td>
  </tr>
  <tr>
    <td>10 1 1 10 8 2 0</td>
    <td></td>
    <td>0 0 23 20 33 19</td>
    <td></td>
  </tr>
  <tr>
    <td>11 1 1 8 35 2 0</td>
    <td></td>
    <td>0 0 17 41 29 40</td>
    <td></td>
  </tr>
  <tr>
    <td>12 1 1 18 47 2 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>13 1 1 29 45 2 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>14 1 1 36 18 2 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>15 0 1 20 26 4 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>0 SPECIES: 4</th>
    <th>PERSONALITY: MECHAN</th>
    <th>SPECIES: 7</th>
    <th>PERSONALITY: ELOWAN</th>
  </tr>
  <tr>
    <td>1 CLASS: SCOUT</td>
    <td>ACCELERATION: 6</td>
    <td>CLASS: WARSHIP</td>
    <td>ACCELERATION: 14</td>
  </tr>
  <tr>
    <td>2 SHIELD-POINTS: 400</td>
    <td>ARMOR-POINTS: 100</td>
    <td>SHIELD-POINTS: 1000</td>
    <td>ARMOR-POINTS: 10</td>
  </tr>
  <tr>
    <td>3 MISSILE-CLASS: 2</td>
    <td>LASER-CLASS: 0</td>
    <td>MISSILE-CLASS: 3</td>
    <td>LASER-CLASS: 0</td>
  </tr>
  <tr>
    <td>4 MAX-TEMP: 1750</td>
    <td>ENDURUM: 3</td>
    <td>MAX-TEMP: 2700</td>
    <td>ENDURUM: 6</td>
  </tr>
  <tr>
    <td>5 ELEMENT1: iron</td>
    <td>ELEMENT2: magnesium</td>
    <td>ELEMENT1: nickel</td>
    <td>ELEMENT2: molybdenum ELEMENT3: plutonium</td>
  </tr>
  <tr>
    <td>6 DEBRIS1: 10</td>
    <td>DEBRIS2: 4</td>
    <td>DEBRIS1: 4</td>
    <td>DEBRIS2: 4 DEBRIS3: 2</td>
  </tr>
  <tr>
    <td>7 POWER: 260</td>
    <td>BLT: ( n/a ) DIRECTIONAL: TRUE</td>
    <td>POWER: 15</td>
    <td>BLT: ( n/a ) DIRECTIONAL: TRUE</td>
  </tr>
  <tr>
    <td>8 ( ?life ) ( ?circle ) ( x/ctr ) ( v/ctr ) ( x/r ) ( v )</td>
    <td></td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( v/ctr ) ( x/r ) ( v )</td>
    <td></td>
  </tr>
  <tr>
    <td>9 READINGS: 0</td>
    <td>1 33 26 3 0</td>
    <td>READINGS: 1</td>
    <td>0 13 18 23 17</td>
  </tr>
  <tr>
    <td>10 0 0 23 40 33 40</td>
    <td></td>
    <td>1 0 4 33 17 31</td>
    <td></td>
  </tr>
  <tr>
    <td>11 0 0 23 14 33 14</td>
    <td></td>
    <td>0 0 22 9 34 8</td>
    <td></td>
  </tr>
  <tr>
    <td>12 -1 0 0 0 0 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>13 -1 0 0 0 0 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>14 -1 0 0 0 0 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>15 -1 0 0 0 0 0</td>
    <td></td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
</table>
<table>
  <tr>
    <th></th>
    <th>SPECIES: 8</th>
    <th>PERSONALITY: THRYNN</th>
    <th>SPECIES: 11</th>
    <th>PERSONALITY: VELOX</th>
  </tr>
  <tr>
    <td>1</td>
    <td>CLASS: TRANSPORT</td>
    <td>ACCELERATION: 3</td>
    <td>CLASS: TRANSPORT</td>
    <td>ACCELERATION: 7</td>
  </tr>
  <tr>
    <td>2</td>
    <td>SHIELD-POINTS: 200</td>
    <td>ARMOR-POINTS: 300</td>
    <td>SHIELD-POINTS: 400</td>
    <td>ARMOR-POINTS: 200</td>
  </tr>
  <tr>
    <td>3</td>
    <td>MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 2</td>
    <td>MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 1</td>
  </tr>
  <tr>
    <td>4</td>
    <td>MAX-TEMP: 1750</td>
    <td>ENDURUM: 4</td>
    <td>MAX-TEMP: 1750</td>
    <td>ENDURUM: 4</td>
  </tr>
  <tr>
    <td>5</td>
    <td>ELEMENT1: copper</td>
    <td>ELEMENT2: zinc</td>
    <td>ELEMENT3: magnesium</td>
    <td>ELEMENT1: cobalt</td>
  </tr>
  <tr>
    <td>6</td>
    <td>DEBRIS1: 0</td>
    <td>DEBRIS2: 4</td>
    <td>DEBRIS3: 2</td>
    <td>DEBRIS1: 12</td>
  </tr>
  <tr>
    <td>7</td>
    <td>POWER: 8</td>
    <td>BLT: ( n/a )</td>
    <td>DIRECTIONAL: TRUE</td>
    <td>POWER: 10</td>
  </tr>
  <tr>
    <td>8</td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td></td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td></td>
  </tr>
  <tr>
    <td>9</td>
    <td>READINGS: 1</td>
    <td>0 8 36 9 22</td>
    <td>READINGS: 1</td>
    <td>1 2 27 2 0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>0</td>
    <td>0 22 16 36 15</td>
    <td>0</td>
    <td>1 15 27 3 0</td>
  </tr>
  <tr>
    <td>11</td>
    <td>0</td>
    <td>0 22 33 36 32</td>
    <td>0</td>
    <td>0 31 5 39 2</td>
  </tr>
  <tr>
    <td>12</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 31 52 39 49</td>
  </tr>
  <tr>
    <td>13</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
  <tr>
    <td>14</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
  <tr>
    <td>15</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
</table>

<table>
  <tr>
    <th></th>
    <th>SPECIES: 9</th>
    <th>PERSONALITY: THRYNN</th>
    <th>SPECIES: 12</th>
    <th>PERSONALITY: VELOX</th>
  </tr>
  <tr>
    <td>1</td>
    <td>CLASS: SCOUT</td>
    <td>ACCELERATION: 6</td>
    <td>CLASS: SCOUT</td>
    <td>ACCELERATION: 13</td>
  </tr>
  <tr>
    <td>2</td>
    <td>SHIELD-POINTS: 400</td>
    <td>ARMOR-POINTS: 400</td>
    <td>SHIELD-POINTS: 600</td>
    <td>ARMOR-POINTS: 100</td>
  </tr>
  <tr>
    <td>3</td>
    <td>MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 5</td>
    <td>MISSILE-CLASS: 2</td>
    <td>LASER-CLASS: 0</td>
  </tr>
  <tr>
    <td>4</td>
    <td>MAX-TEMP: 1750</td>
    <td>ENDURUM: 2</td>
    <td>MAX-TEMP: 2200</td>
    <td>ENDURUM: 3</td>
  </tr>
  <tr>
    <td>5</td>
    <td>ELEMENT1: copper</td>
    <td>ELEMENT2: zinc</td>
    <td>ELEMENT3: magnesium</td>
    <td>ELEMENT1: cobalt</td>
  </tr>
  <tr>
    <td>6</td>
    <td>DEBRIS1: 4</td>
    <td>DEBRIS2: 2</td>
    <td>DEBRIS3: 1</td>
    <td>DEBRIS1: 7</td>
  </tr>
  <tr>
    <td>7</td>
    <td>POWER: 15</td>
    <td>BLT: ( n/a )</td>
    <td>DIRECTIONAL: TRUE</td>
    <td>POWER: 20</td>
  </tr>
  <tr>
    <td>8</td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td></td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td></td>
  </tr>
  <tr>
    <td>9</td>
    <td>READINGS: 1</td>
    <td>1 12 27 4 0</td>
    <td>READINGS: 1</td>
    <td>1 6 26 2 0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>0</td>
    <td>0 16 10 31 9</td>
    <td>0</td>
    <td>1 19 26 2 0</td>
  </tr>
  <tr>
    <td>11</td>
    <td>0</td>
    <td>0 16 35 31 34</td>
    <td>0</td>
    <td>0 25 13 33 10</td>
  </tr>
  <tr>
    <td>12</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 25 42 33 39</td>
  </tr>
  <tr>
    <td>13</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
  <tr>
    <td>14</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
  <tr>
    <td>15</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
</table>

<table>
  <tr>
    <th></th>
    <th>SPECIES: 10</th>
    <th>PERSONALITY: THRYNN</th>
    <th>SPECIES: 13</th>
    <th>PERSONALITY: VELOX</th>
  </tr>
  <tr>
    <td>1</td>
    <td>CLASS: WARSHIP</td>
    <td>ACCELERATION: 6</td>
    <td>CLASS: WARSHIP</td>
    <td>ACCELERATION: 11</td>
  </tr>
  <tr>
    <td>2</td>
    <td>SHIELD-POINTS: 600</td>
    <td>ARMOR-POINTS: 500</td>
    <td>SHIELD-POINTS: 800</td>
    <td>ARMOR-POINTS: 500</td>
  </tr>
  <tr>
    <td>3</td>
    <td>MISSILE-CLASS: 3</td>
    <td>LASER-CLASS: 5</td>
    <td>MISSILE-CLASS: 4</td>
    <td>LASER-CLASS: 3</td>
  </tr>
  <tr>
    <td>4</td>
    <td>MAX-TEMP: 2200</td>
    <td>ENDURUM: 7</td>
    <td>MAX-TEMP: 2200</td>
    <td>ENDURUM: 8</td>
  </tr>
  <tr>
    <td>5</td>
    <td>ELEMENT1: copper</td>
    <td>ELEMENT2: zinc</td>
    <td>ELEMENT3: magnesium</td>
    <td>ELEMENT1: cobalt</td>
  </tr>
  <tr>
    <td>6</td>
    <td>DEBRIS1: 6</td>
    <td>DEBRIS2: 3</td>
    <td>DEBRIS3: 2</td>
    <td>DEBRIS1: 10</td>
  </tr>
  <tr>
    <td>7</td>
    <td>POWER: 22</td>
    <td>BLT: ( n/a )</td>
    <td>DIRECTIONAL: TRUE</td>
    <td>POWER: 25</td>
  </tr>
  <tr>
    <td>8</td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td></td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td></td>
  </tr>
  <tr>
    <td>9</td>
    <td>READINGS: 1</td>
    <td>1 14 27 6 0</td>
    <td>READINGS: 1</td>
    <td>1 2 27 2 0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>0</td>
    <td>0 18 4 33 3</td>
    <td>0</td>
    <td>1 19 27 3 0</td>
  </tr>
  <tr>
    <td>11</td>
    <td>0</td>
    <td>0 13 10 28 9</td>
    <td>0</td>
    <td>0 19 13 28 11</td>
  </tr>
  <tr>
    <td>12</td>
    <td>0</td>
    <td>0 13 46 28 45</td>
    <td>0</td>
    <td>0 31 6 39 3</td>
  </tr>
  <tr>
    <td>13</td>
    <td>0</td>
    <td>0 10 52 33 51</td>
    <td>0</td>
    <td>0 19 43 28 41</td>
  </tr>
  <tr>
    <td>14</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>0</td>
    <td>0 31 51 39 48</td>
  </tr>
  <tr>
    <td>15</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
    <td>-1</td>
    <td>0 0 0 0 0</td>
  </tr>
</table>
<table>
  <tr>
    <th>0 SPECIES: 14</th>
    <th>PERSONALITY: GAZURTOID</th>
    <th>SPECIES: 17</th>
    <th>PERSONALITY: UHLEK</th>
  </tr>
  <tr>
    <td>1 CLASS: SCOUT</td>
    <td>ACCELERATION: 8</td>
    <td>CLASS: WARSHIP</td>
    <td>ACCELERATION: 12</td>
  </tr>
  <tr>
    <td>2 SHIELD-POINTS: 200</td>
    <td>ARMOR-POINTS: 500</td>
    <td>SHIELD-POINTS: 1400</td>
    <td>ARMOR-POINTS: 1000</td>
  </tr>
  <tr>
    <td>3 MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 4</td>
    <td>MISSILE-CLASS: 5</td>
    <td>LASER-CLASS: 0</td>
  </tr>
  <tr>
    <td>4 MAX-TEMP: 2700</td>
    <td>ENDURUM: 10</td>
    <td>MAX-TEMP: 3200</td>
    <td>ENDURUM: 30</td>
  </tr>
  <tr>
    <td>5 ELEMENT1: molybdenum</td>
    <td>ELEMENT2: tin</td>
    <td>ELEMENT1: magnesium</td>
    <td>ELEMENT2: titanium</td>
  </tr>
  <tr>
    <td>6 DEBRIS1: 12</td>
    <td>DEBRIS2: 5</td>
    <td>ELEMENT1: aluminum</td>
    <td>ELEMENT2: titanium</td>
  </tr>
  <tr>
    <td>7 POWER: 60</td>
    <td>DEBRIS3: 2</td>
    <td>DEBRIS1: 19</td>
    <td>DEBRIS2: 14</td>
  </tr>
  <tr>
    <td>8 ( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td>DIRECTIONAL: TRUE</td>
    <td>POWER: 256</td>
    <td>DEBRIS3: 0</td>
  </tr>
  <tr>
    <td>9 READINGS: 1</td>
    <td>1 1 21 16 2 0</td>
    <td>READINGS: 1</td>
    <td>1 1 28 16 4 0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>1 1 13 26 3 0</td>
    <td></td>
    <td>1 1 26 27 4 0</td>
  </tr>
  <tr>
    <td>11</td>
    <td>0 16 35 17 34</td>
    <td></td>
    <td>1 1 28 38 4 0</td>
  </tr>
  <tr>
    <td>12</td>
    <td>1 1 21 39 3 0</td>
    <td>-1 0 1 35 27 4 0</td>
    <td></td>
  </tr>
  <tr>
    <td>13</td>
    <td>0 26 29 27 28</td>
    <td>-1 0 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>14</td>
    <td>0 24 21 25 19</td>
    <td>-1 0 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>15</td>
    <td>0 21 27 4 0</td>
    <td>-1 0 0 0 0 0 0</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>0 SPECIES: 15</th>
    <th>PERSONALITY: GAZURTOID</th>
    <th>SPECIES: 18</th>
    <th>PERSONALITY: VELOX-PROBE</th>
  </tr>
  <tr>
    <td>1 CLASS: WARSHIP</td>
    <td>ACCELERATION: 6</td>
    <td>CLASS: UNDEFINED</td>
    <td>ACCELERATION: 15</td>
  </tr>
  <tr>
    <td>2 SHIELD-POINTS: 200</td>
    <td>ARMOR-POINTS: 800</td>
    <td>SHIELD-POINTS: 1000</td>
    <td>ARMOR-POINTS: 1000</td>
  </tr>
  <tr>
    <td>3 MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 5</td>
    <td>MISSILE-CLASS: 3</td>
    <td>LASER-CLASS: 3</td>
  </tr>
  <tr>
    <td>4 MAX-TEMP: 3200</td>
    <td>ENDURUM: 15</td>
    <td>MAX-TEMP: 3200</td>
    <td>ENDURUM: 10</td>
  </tr>
  <tr>
    <td>5 ELEMENT1: molybdenum</td>
    <td>ELEMENT2: tin</td>
    <td>ELEMENT1: cobalt</td>
    <td>ELEMENT2: molybdenum</td>
  </tr>
  <tr>
    <td>6 DEBRIS1: 13</td>
    <td>DEBRIS2: 7</td>
    <td>DEBRIS1: 3</td>
    <td>DEBRIS2: 1</td>
  </tr>
  <tr>
    <td>7 POWER: 120</td>
    <td>DEBRIS3: 4</td>
    <td>POWER: 256</td>
    <td>DEBRIS3: 0</td>
  </tr>
  <tr>
    <td>8 ( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td>DIRECTIONAL: TRUE</td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td>DIRECTIONAL: TRUE</td>
  </tr>
  <tr>
    <td>9 READINGS: 1</td>
    <td>0 15 22 16 20</td>
    <td>READINGS: 0</td>
    <td>1 17 26 3 0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>1 13 31 3 0</td>
    <td></td>
    <td>0 1 23 26 3 0</td>
  </tr>
  <tr>
    <td>11</td>
    <td>1 18 41 3 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>12</td>
    <td>1 29 34 3 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>13</td>
    <td>1 29 17 2 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>14</td>
    <td>1 23 14 3 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>15</td>
    <td>0 22 27 5 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
</table>

<table>
  <tr>
    <th>0 SPECIES: 16</th>
    <th>PERSONALITY: UHLEK</th>
    <th>SPECIES: 19</th>
    <th>PERSONALITY: NOMAD</th>
  </tr>
  <tr>
    <td>1 CLASS: SCOUT</td>
    <td>ACCELERATION: 20</td>
    <td>CLASS: UNDEFINED</td>
    <td>ACCELERATION: 2</td>
  </tr>
  <tr>
    <td>2 SHIELD-POINTS: 1000</td>
    <td>ARMOR-POINTS: 1000</td>
    <td>SHIELD-POINTS: 0</td>
    <td>ARMOR-POINTS: 5</td>
  </tr>
  <tr>
    <td>3 MISSILE-CLASS: 5</td>
    <td>LASER-CLASS: 0</td>
    <td>MISSILE-CLASS: 0</td>
    <td>LASER-CLASS: 0</td>
  </tr>
  <tr>
    <td>4 MAX-TEMP: 3200</td>
    <td>ENDURUM: 20</td>
    <td>MAX-TEMP: 1500</td>
    <td>ENDURUM: 1</td>
  </tr>
  <tr>
    <td>5 ELEMENT1: aluminum</td>
    <td>ELEMENT2: titanium</td>
    <td>ELEMENT1: iron</td>
    <td>ELEMENT2: magnesium</td>
  </tr>
  <tr>
    <td>6 DEBRIS1: 14</td>
    <td>DEBRIS2: 11</td>
    <td>DEBRIS1: 1</td>
    <td>DEBRIS2: 1</td>
  </tr>
  <tr>
    <td>7 POWER: 256</td>
    <td>DEBRIS3: 0</td>
    <td>POWER: 256</td>
    <td>DEBRIS3: 0</td>
  </tr>
  <tr>
    <td>8 ( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td>DIRECTIONAL: TRUE</td>
    <td>( ?life ) ( ?circle ) ( x/ctr ) ( y/ctr ) ( x/r ) ( y )</td>
    <td>DIRECTIONAL: TRUE</td>
  </tr>
  <tr>
    <td>9 READINGS: 1</td>
    <td>1 18 23 4 0</td>
    <td>READINGS: 0</td>
    <td>1 15 30 4 0</td>
  </tr>
  <tr>
    <td>10</td>
    <td>1 18 31 4 0</td>
    <td></td>
    <td>0 36 34 37 26</td>
  </tr>
  <tr>
    <td>11</td>
    <td>0 28 27 4 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>12</td>
    <td>0 0 0 0 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>13</td>
    <td>-1 0 0 0 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>14</td>
    <td>-1 0 0 0 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
  <tr>
    <td>15</td>
    <td>-1 0 0 0 0</td>
    <td>-1 0 0 0 0 0</td>
    <td></td>
  </tr>
</table>
0 SPECIES: 20    PERSONALITY: MYSTERION
1 CLASS: UNDEFINED    ACCELERATION: 25    MASS: 62000
2 SHIELD-POINTS: 30000    ARMOR-POINTS: 1000    PLASMA: FALSE
3 MISSILE-CLASS: 0    LASER-CLASS: 0    FIRING-RATE: 0
4 MAX-TEMP: 60000    ENDURUM: 0
5 ELEMENT1: rodium    ELEMENT2: 0    ELEMENT3: 0
6 DEBRIS1: 10    DEBRIS2: 0    DEBRIS3: 0
7 POWER: 0    BLT: ( n/a )    DIRECTIONAL: FALSE
8   (?life) (?circle) (x/ctr) (y/ctr) (x/r) (y)
9 READINGS: 1    1    20    27    9    0
10    -1    0    20    27    9    0
11    -1    0    0    0    0    0
12    -1    0    0    0    0    0
13    -1    0    0    0    0    0
14    -1    0    0    0    0    0
15    -1    0    0    0    0    0

SPECIES: 23    PERSONALITY: DERELICT
CLASS: TRANSPORT    ACCELERATION: 0    MASS: 2000
SHIELD-POINTS: 0    ARMOR-POINTS: 100    PLASMA: FALSE
MISSILE-CLASS: 0    LASER-CLASS: 0    FIRING-RATE: 0
MAX-TEMP: 3200    ENDURUM: 0
ELEMENT1: iron    ELEMENT2: magnesium    ELEMENT3: 0
DEBRIS1: 5    DEBRIS2: 2    DEBRIS3: 0
POWER: 0    BLT: ( n/a )    DIRECTIONAL: TRUE
(?life) (?circle) (x/ctr) (y/ctr) (x/r) (y)
READINGS: -1    0    0    0    0    0
-1    0    0    0    0    0
-1    0    0    0    0    0
-1    0    0    0    0    0
-1    0    0    0    0    0

0 SPECIES: 21    PERSONALITY: ENTERPRISE
1 CLASS: UNDEFINED    ACCELERATION: 17    MASS: 19000
2 SHIELD-POINTS: 1000    ARMOR-POINTS: 1000    PLASMA: FALSE
3 MISSILE-CLASS: 5    LASER-CLASS: 5    FIRING-RATE: 3
4 MAX-TEMP: 3200    ENDURUM: 0
5 ELEMENT1: promethium    ELEMENT2: tungsten    ELEMENT3: titanium
6 DEBRIS1: 4    DEBRIS2: 4    DEBRIS3: 3
7 POWER: 256    BLT: ( n/a )    DIRECTIONAL: TRUE
8   (?life) (?circle) (x/ctr) (y/ctr) (x/r) (y)
9 READINGS: 1    1    9    29    6    0
10    1    0    20    31    29    27
11    0    0    24    18    38    16
12    0    0    24    42    38    40
13    -1    0    0    0    0    0
14    -1    0    0    0    0    0
15    -1    0    0    0    0    0

SPECIES: 24    PERSONALITY: STARPORT
CLASS: UNDEFINED    ACCELERATION: 0    MASS: 40000
SHIELD-POINTS: 1000    ARMOR-POINTS: 1000    PLASMA: FALSE
MISSILE-CLASS: 5    LASER-CLASS: 0    FIRING-RATE: 0
MAX-TEMP: 3200    ENDURUM: 250
ELEMENT1: promethium    ELEMENT2: titanium    ELEMENT3: aluminum
DEBRIS1: 50    DEBRIS2: 46    DEBRIS3: 44
POWER: 256    BLT: ( n/a )    DIRECTIONAL: FALSE
(?life) (?circle) (x/ctr) (y/ctr) (x/r) (y)
READINGS: 1    31    38    2    0    0
1    31    26    2    0    0
1    10    28    2    0    0
1    10    26    2    0    0
1    20    6    2    0    0
1    20    48    2    0    0
-1    0    0    0    0    0

0 SPECIES: 22    PERSONALITY: MINSTREL
1 CLASS: UNDEFINED    ACCELERATION: 1    MASS: 2
2 SHIELD-POINTS: 0    ARMOR-POINTS: 5    PLASMA: FALSE
3 MISSILE-CLASS: 0    LASER-CLASS: 0    FIRING-RATE: 0
4 MAX-TEMP: 3200    ENDURUM: 0
5 ELEMENT1: 0    ELEMENT2: 0    ELEMENT3: 0
6 DEBRIS1: 0    DEBRIS2: 0    DEBRIS3: 0
7 POWER: 0    BLT: ( n/a )    DIRECTIONAL: FALSE
8   (?life) (?circle) (x/ctr) (y/ctr) (x/r) (y)
9 READINGS: 1    1    20    29    5    0
10    -1    0    0    0    0    0
11    -1    0    0    0    0    0
12    -1    0    0    0    0    0
13    -1    0    0    0    0    0
14    -1    0    0    0    0    0
15    -1    0    0    0    0    0

FORGET VES-PERSONALITY