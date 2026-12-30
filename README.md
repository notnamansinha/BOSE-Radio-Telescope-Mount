# BOSE: build your own radio telescope mount

**The full step-by-step guide on Instructables:** [Why Five Legs? Math That Keeps Our Radio Telescope Standing](https://www.instructables.com/Why-Five-Legs-Math-That-Keeps-Our-Radio-Telescope-/)
**Author:** Naman Kumar Sinha · [GitHub](https://github.com/notnamansinha)
**Licence:** drawings, CAD, photos, videos and text CC BY-SA 4.0; code MIT (see [LICENSE](LICENSE))

**Fully open source.** This README is the whole build guide, and every drawing, CAD file and part list you need is in this repository, so you can make it yourself.

<p align="center"><img src="images/00-cover.jpg" alt="The finished mount with its horn, standing on five legs" width="820"><br><sub>The finished mount with its horn</sub></p>

## Start here

1. Read [what it is](#introduction) (one minute).
2. Collect the [supplies](#supplies).
3. Follow [the steps in order](#contents). Each one says what to check before you move on.

## Repository map

| Folder | What is in it |
|---|---|
| [01_bill_of_materials](01_bill_of_materials) | Every part you make or buy, with quantity, size, drawing and CAD |
| [02_cad](02_cad) | The whole mount for Fusion and as STEP, every part as STEP and STL, and the scripts that build them |
| [03_drawings](03_drawings) | 14 fabrication sheets, as one PDF and as pictures, and the horn team's bracket DWGs |
| [04_timelapse_videos](04_timelapse_videos) | The full time-lapses of the build |
| [05_design_notes_and_math](05_design_notes_and_math) | Optional: why it is built this way, the sizing calculator and the code |
| [06_reports](06_reports) | The full report and the supporting calculations |
| [images](images) | The pictures in this guide |

<a id="introduction"></a>

## Introduction

This is a welded steel alt-azimuth mount that lets **one person** point a 7.5 kg horn antenna anywhere in the sky and let go. It stands on five legs, needs no brake or gears, and comes apart into three pieces.

<p align="center"><img src="images/turning-the-horn.gif" alt="One person turning the horn in elevation by one handle" width="330"></p>

We built it as Phase III of the BOSE Antenna project at Ahmedabad University, to replace a stand that took two or three people to move. The receiver comes next, so this horn hasn't observed the hydrogen line yet.

### At a glance
- **Cost:** under ₹5,000 (about US$55) apart from the horn, mostly because we used scrap steel
- **Time:** about 12 hours of welding and 6 of machining
- **Tools:** TIG and stick welders, a cut-off saw, a pillar drill, a lathe and a milling machine, or a workshop that has them
- **Skills:** welding and lathe work. If you have never TIG welded, learn from someone who has, as we did

<a id="contents"></a>

## The steps, in order

| Step | What you do | Check before you move on |
|---|---|---|
| [1. Download the files](#step-1) | drawings, CAD and parts list | the drawings are printed |
| [2. Cut the legs](#step-2) | five legs with pointed hub ends | neighbouring feet are 882 mm apart |
| [3. Weld the base](#step-3) | legs, hub, pillar, turntable plate | all five feet touch the floor and the plate is level |
| [4. Build the fork](#step-4) | fork, sleeves, turntable bearing | one straight bar slides through both sleeves |
| [5. Make the locks](#step-5) | two screws with T-handles | the rubber tips clear the plate by 4 mm |
| [6. Turn the axles](#step-6) | axles, rubber bushes, handles | each axle passes the grip test |
| [7. Make the brackets](#step-7) | channel and wedge plates for the horn | the horn swings freely |
| [8. Clean and paint](#step-8) | buff and prime | primed the same day |
| [9. Put it together](#step-9) | assemble and balance | tilt the horn, let go, and it stays |
| [10. Point it](#step-10) | set altitude and azimuth by hand | the horn is on target |
| [11. Results](#step-11) | how ours turned out | – |

**Safety:** this is welding, grinding and lathe work. Read the safety line at the top of each step, and if you're new to welding, work with someone who isn't.

<a id="supplies"></a>

## Supplies

Lengths are net, so allow extra for saw cuts. For quantities, cut sizes, drawings and CAD for every part, open the **[bill of materials](01_bill_of_materials/README.md)**.

### Steel
- 50 × 50 × 2 mm square tube (SHS), 6.15 m
- 5 mm mild steel plate: Ø330 and Ø110 discs, two 100 × 70 mm caps, and offcuts for the packers ([step 7](#step-7))
- Ø50 mm round bar, 200 mm
- Pipe, 53 mm OD × 5 mm wall, 200 mm (two sleeves)
- 1-inch nominal-bore steel pipe, 33.7 mm OD × 2.6 mm wall, 760 mm plus extra for facing (two axles)
- Ø16 × 2 mm tube, 220 mm (two lock handles)
- 70 × 40 × 3 mm channel, 140 mm, and 3 mm sheet for two 303/255 × 95 mm wedge plates (brackets)

### Bought parts
- The horn, 7.5 kg ([How Accurately Does It Have to Point?](05_design_notes_and_math/README.md#step-2)), or your own antenna
- Lazy-susan bearing, 120 mm square × 12 mm, ball race ≤ Ø65 mm, rated ≥ 100 kg ([D04](03_drawings/sheets/D04-P04-turntable-plate.jpg), [which bearing](01_bill_of_materials/README.md#bearing))
- 4 rubber bushes, 33 mm bore × 43 mm OD × 50 mm
- 2 galvanised (GI) 1-inch tees and 400 mm of 1-inch GI pipe (handles)
- 2 M10 × 150 fully threaded hex screws, grade 8.8, with 2 nuts, 2 washers and 2 Ø18 rubber tips (locks)
- 14 M8 bolts (12 × 25 mm, 2 × 65 mm), 14 nuts, 14 washers
- Red oxide primer, PTFE thread tape, aluminium tape for the horn's seams

### Welding
- TIG welder (ours is a 315 A inverter), argon, ER70S-2 filler 1.6 to 3.2 mm, 2 % lanthanated tungsten 1.6 and 2.4 mm
- Stick welder and Ø3.15 mm E6013 electrodes, for the sleeves

### Tools
- Abrasive cut-off saw, angle grinder with cutting, grinding and flap discs
- Pillar drill, 8.5 and 10.5 mm bits
- Lathe that cuts a 1-inch BSP taper thread (or a 1-inch BSPT die), with a pipe centre for the 28.5 mm bore; milling machine
- 13 mm and 16 or 17 mm spanners, a slim 13 mm spanner (jaw ≤ 5.5 mm), pipe wrench, torque wrench (2–4 N·m)
- Tape measure, square, protractor, rule, straight edge, scriber, clamps, spirit level, calipers, 25–50 mm micrometer
- Straight bar or pipe, 950 mm or longer, a close sliding fit in the 43 mm sleeves ([step 4](#step-4))
- Two 0.80 kg and two 2.25 kg masses (water bottles will do), cord and a pulley ([step 6](#step-6))
- Rope, string and a heavy weight ([Our Balance Prediction Was Wrong. Why?](05_design_notes_and_math/README.md#step-7)), clinometer and compass ([step 10](#step-10))
- Auto-darkening helmet, leather gloves, safety glasses, face shield, ear defenders, closed shoes, respirator

### Software
- Autodesk Fusion, and Python 3 with NumPy, SciPy, Matplotlib and ReportLab if you want if you want to rerun [the calculations](05_design_notes_and_math/README.md)

## Fit your own antenna

1. **Weigh it and measure its opening.** Put both into the [sizing calculator](05_design_notes_and_math/BOSE-mount-sizing-calculator.csv) (opens in Excel or Google Sheets).
2. **Set the leg length** it suggests, or keep ours.
3. **Find its balance point** by hanging it from a rope with everything fitted, and put the axle there.
4. **Redraw the two brackets** ([D11 and D12](03_drawings/README.md)) to suit its sides.

<a id="step-1"></a>

## Step 1: Download the Files

You don't have to draw anything. Take what you need:

| You want to… | Open |
|---|---|
| buy and collect parts | [bill of materials](01_bill_of_materials/README.md) |
| cut and weld | [fabrication drawings, 14 sheets (PDF)](03_drawings/BOSE-mount-fabrication-drawings.pdf), or [each sheet as a picture](03_drawings/README.md) |
| see one part in 3D | [bill of materials](01_bill_of_materials/README.md): every part has a STEP file and a 3D view |
| open the whole mount | [Fusion](02_cad/BOSE-mount-assembly.f3d) or [STEP](02_cad/BOSE-mount-assembly.step) |
| change the size | [the Fusion scripts](02_cad/README.md) |

Where the CAD and a drawing differ, follow the drawing.

<table>
<tr><td width="50%" valign="top"><a href="images/s08-1.jpg"><img src="images/s08-1.jpg" alt="The as-built model in Fusion"></a><br><sub>The as-built model in Fusion, one component per part number</sub></td><td width="50%" valign="top"><a href="images/00-3.jpg"><img src="images/00-3.jpg" alt="Exploded view with part names"></a><br><sub>Exploded view with part names</sub></td></tr>
</table>

[Back to the contents](#contents)

<a id="step-2"></a>

## Step 2: Cut the Legs

<table>
<tr><td width="50%" valign="top"><a href="images/s10-1.gif"><img src="images/s10-1.gif" alt="Cutting steel on the abrasive cut-off saw"></a><br><sub>Cutting steel on the abrasive cut-off saw</sub></td><td width="50%" valign="top"><a href="images/s10-2.jpg"><img src="images/s10-2.jpg" alt="Fig. 8. Leg hub-end geometry"></a><br><sub>Fig. 8. Leg hub-end geometry</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s10-3.gif"><img src="images/s10-3.gif" alt="Grinding a leg's hub end in the vice"></a><br><sub>Grinding a leg's hub end in the vice</sub></td><td width="50%" valign="top"><a href="images/s10-4.gif"><img src="images/s10-4.gif" alt="Buffing and grinding the tube before marking out"></a><br><sub>Buffing and grinding the tube before marking out</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s10-5.jpg"><img src="images/s10-5.jpg" alt="Drawing D01: leg"></a><br><sub>Drawing D01: leg</sub></td><td width="50%"></td></tr>
</table>

**Safety:** a cut-off saw throws sparks and hot grit several metres. Clamp the tube in the saw's vice, wear safety glasses, gloves and ear defenders, and keep people and anything flammable out of the way.

Five legs meet at the hub 360°/5 = 72° apart, and each joint splits that angle in half. So the hub end of every leg is a point with two faces at 36° to the leg's axis, running back 25 mm / tan 36° = 34.4 mm to the side wall (Fig. 8, drawing [D01](03_drawings/sheets/D01-P01-leg.jpg)).

1. Cut five lengths of 50 × 50 × 2 tube, each 750 mm from the point to the square foot end.
2. Mark both 36° faces with a protractor and scriber. If your saw's vice turns only to 45°, cut at 45° so the blade just touches the line at the point, then grind the leftover wedge back to the line.
3. Deburr and grind the faces flat, with the leg clamped, the grinder's guard on and a face shield.
4. Lay the legs out on a flat floor with their points touching. Neighbouring feet should be 2 × 750 × sin 36° = 882 mm apart, centre to centre. Grind the hub faces until all five gaps match.

**Files for this step:** [P01_Leg.step](02_cad/parts_step/P01_Leg.step)

**Full time-lapses** (click to play)

<table>
<tr><td width="25%" valign="top"><a href="04_timelapse_videos/cutting-on-the-cut-off-saw.mp4"><img src="04_timelapse_videos/posters/cutting-on-the-cut-off-saw.jpg" alt="Cutting on the cut-off saw"></a><br><sub>▶ Cutting on the cut-off saw (17 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/buffing-the-tube-before-marking.mp4"><img src="04_timelapse_videos/posters/buffing-the-tube-before-marking.jpg" alt="Buffing and grinding the tube before marking"></a><br><sub>▶ Buffing and grinding the tube before marking (23 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/grinding-a-leg-end-in-the-vice.mp4"><img src="04_timelapse_videos/posters/grinding-a-leg-end-in-the-vice.jpg" alt="Grinding a leg end in the vice"></a><br><sub>▶ Grinding a leg end in the vice (59 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/grinding-at-the-bench-1.mp4"><img src="04_timelapse_videos/posters/grinding-at-the-bench-1.jpg" alt="Grinding at the bench, 1"></a><br><sub>▶ Grinding at the bench, 1 (9 s)</sub></td></tr>
<tr><td width="25%" valign="top"><a href="04_timelapse_videos/grinding-at-the-bench-2.mp4"><img src="04_timelapse_videos/posters/grinding-at-the-bench-2.jpg" alt="Grinding at the bench, 2"></a><br><sub>▶ Grinding at the bench, 2 (18 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/grinding-at-the-bench-3.mp4"><img src="04_timelapse_videos/posters/grinding-at-the-bench-3.jpg" alt="Grinding at the bench, 3"></a><br><sub>▶ Grinding at the bench, 3 (20 s)</sub></td></tr>
</table>


[Back to the contents](#contents)

<a id="step-3"></a>

## Step 3: Weld the Base

<table>
<tr><td width="50%" valign="top"><a href="images/s11-1.gif"><img src="images/s11-1.gif" alt="Welding at the hub, with the pillar and plate on"></a><br><sub>Welding at the hub, with the pillar and plate on</sub></td><td width="50%" valign="top"><a href="images/s11-2.jpg"><img src="images/s11-2.jpg" alt="The pillar-to-plate weld"></a><br><sub>The pillar-to-plate weld</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s11-3.jpg"><img src="images/s11-3.jpg" alt="Table VII. Welding parameters (TIG and stick)"></a><br><sub>Table VII. Welding parameters (TIG and stick)</sub></td><td width="50%" valign="top"><a href="images/s11-4.jpg"><img src="images/s11-4.jpg" alt="A leg-to-hub joint"></a><br><sub>A leg-to-hub joint</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s11-6.jpg"><img src="images/s11-6.jpg" alt="Welder display: 80 A set for the 2 mm tube"></a><br><sub>Welder display: 80 A set for the 2 mm tube</sub></td><td width="50%" valign="top"><a href="images/s11-7.jpg"><img src="images/s11-7.jpg" alt="The finished base"></a><br><sub>The finished base</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s11-10.jpg"><img src="images/s11-10.jpg" alt="Drawing D04: turntable plate"></a><br><sub>Drawing D04: turntable plate</sub></td><td width="50%"></td></tr>
</table>

**Safety:** a TIG arc gives off strong UV. Wear an auto-darkening helmet, leather gloves, long sleeves and closed shoes, and screen off anyone nearby.

Table VII gives starting settings and weld sizes for every joint [[9]](#ref-9), [[10]](#ref-10). We welded the 2 mm tube at 80 A DC.

1. Tack the five legs together at the hub on a flat floor and check the 882 mm gaps. Weld in short runs on alternate sides so the heat doesn't pull the legs out of plane. All five feet must touch the floor; a sheet of paper should not slide under any.
2. Weld the Ø110 hub plate centred on top of the hub.
3. Stand the Ø50 × 200 pillar on it, square it in two directions and weld all round with a 5 mm fillet, at Table VII's thick-section current, not the tube's 80 A.
4. Drill the Ø330 turntable plate with 4 × Ø8.5 holes to suit your bearing's lower ring, then weld it level and centred on the pillar, the same way. Check it with a straight edge: 130 mm from the centre, the face must not rise more than 2 mm above the bearing seat, or the lock tips ([step 5](#step-5)) will rub.

The two pillar welds carry the whole tipping load. At the 227 N push of [How Far Can It Lean Before It Tips?](05_design_notes_and_math/README.md#step-4) they still have a safety factor of 4.3 on the AWS D1.1 allowable stress [[13]](#ref-13) ([calculations PDF](06_reports/BOSE-mount-calculations.pdf), section 5).

**Files for this step:** [P02_Hub_plate.step](02_cad/parts_step/P02_Hub_plate.step) · [P03_Pillar.step](02_cad/parts_step/P03_Pillar.step) · [P04_Turntable_plate.step](02_cad/parts_step/P04_Turntable_plate.step)

**Full time-lapses** (click to play)

<table>
<tr><td width="25%" valign="top"><a href="04_timelapse_videos/welding-the-base.mp4"><img src="04_timelapse_videos/posters/welding-the-base.jpg" alt="Welding at the hub"></a><br><sub>▶ Welding at the hub (42 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/welding-a-joint-1.mp4"><img src="04_timelapse_videos/posters/welding-a-joint-1.jpg" alt="Welding a joint, 1"></a><br><sub>▶ Welding a joint, 1 (5 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/welding-a-joint-2.mp4"><img src="04_timelapse_videos/posters/welding-a-joint-2.jpg" alt="Welding a joint, 2"></a><br><sub>▶ Welding a joint, 2 (4 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/working-on-the-base.mp4"><img src="04_timelapse_videos/posters/working-on-the-base.jpg" alt="Working on the base"></a><br><sub>▶ Working on the base (29 s)</sub></td></tr>
<tr><td width="25%" valign="top"><a href="04_timelapse_videos/the-welded-base-up-close.mp4"><img src="04_timelapse_videos/posters/the-welded-base-up-close.jpg" alt="The welded base up close"></a><br><sub>▶ The welded base up close (4 s)</sub></td></tr>
</table>


[Back to the contents](#contents)

<a id="step-4"></a>

## Step 4: Build the Fork and Sleeves, Fit the Turntable

<table>
<tr><td width="50%" valign="top"><a href="images/s12-1.jpg"><img src="images/s12-1.jpg" alt="The fork, welded"></a><br><sub>The fork, welded</sub></td><td width="50%" valign="top"><a href="images/s12-2.gif"><img src="images/s12-2.gif" alt="Welding the fork"></a><br><sub>Welding the fork</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s12-3.gif"><img src="images/s12-3.gif" alt="The alignment check (item 5): one long pipe through both sleeves"></a><br><sub>The alignment check (item 5): one long pipe through both sleeves</sub></td><td width="50%" valign="top"><a href="images/s12-4.jpg"><img src="images/s12-4.jpg" alt="A sleeve on its cap plate"></a><br><sub>A sleeve on its cap plate</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s12-5.jpg"><img src="images/s12-5.jpg" alt="A plate clamped on the pillar drill table"></a><br><sub>A plate clamped on the pillar drill table</sub></td><td width="50%" valign="top"><a href="images/s12-6.gif"><img src="images/s12-6.gif" alt="Drilling a clamped plate on the pillar drill"></a><br><sub>Drilling a clamped plate on the pillar drill</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s12-7.gif"><img src="images/s12-7.gif" alt="The lazy-susan bearing turning freely before fitting"></a><br><sub>The lazy-susan bearing turning freely before fitting</sub></td><td width="50%" valign="top"><a href="images/s12-8.jpg"><img src="images/s12-8.jpg" alt="First dry fit of the fork on the base"></a><br><sub>First dry fit of the fork on the base</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s12-9.jpg"><img src="images/s12-9.jpg" alt="Drawing D05: fork beam"></a><br><sub>Drawing D05: fork beam</sub></td><td width="50%" valign="top"><a href="images/s12-10.jpg"><img src="images/s12-10.jpg" alt="Drawing D06: fork upright"></a><br><sub>Drawing D06: fork upright</sub></td></tr>
</table>

**Safety:** the saw, grinder and welding precautions of steps [2](#step-2) and [3](#step-3) apply here. Clamp every part to the drill table, and wear glasses but no gloves at the drill. Keep the glasses on to chip slag.

The fork is a U: an 860 mm beam and two 770 mm uprights with 45° mitres, 760 mm apart inside (drawings [D05](03_drawings/sheets/D05-P06-fork-beam.jpg) and [D06](03_drawings/sheets/D06-P07-fork-upright.jpg)). A 100 × 70 × 5 mm cap plate tops each upright and carries a sleeve.

**Check your bearing before drilling.** Its ball race must lie inside Ø65 mm, and the upper ring's access hole must sit at least 35° round from the fork bolts, so the 50 mm beam doesn't cover it.

1. Cut, mitre and tack the U. The inside gap should be 760 mm at the bottom and the top, and the outside diagonals equal, √(860² + 770²) ≈ 1154 mm. Then weld it.
2. Drill the beam: 2 × Ø8.5 at ±40 mm for the bearing's upper ring (mark them through from your bearing) and 2 × Ø10.5 at ±130 mm for the lock screws.
3. Weld a cap plate centred on each upright, its 100 mm side along the beam (drawing [D07](03_drawings/sheets/D07-P08-cap-plate.jpg)), with a 3 mm fillet.
4. Cut two 100 mm sleeves from the 53 mm pipe, clean the bores so the bushes push in snugly, and tack one on each cap plate, on the line joining the uprights.
5. **Check alignment.** Slide the long straight bar through both sleeves. If it binds, one is out of line, so fix it now.
6. Weld the sleeves in short runs on opposite sides, with a 5 mm fillet along both sides, then recheck with the bar. Our first TIG weld didn't go deep enough into the 5 mm sleeve, so we ground it out and stick-welded it. Table VII has settings for both.
7. Bolt the bearing between the turntable plate and the fork, heads inside the bearing and nuts outside. Each ring has an access hole: turn it until it lines up with a bolt position on the other ring, and feed the bolt through. Do the fork first: two M8 × 65 up through the beam, no washer under the heads (the gap is only 6 mm). Then four M8 × 25 down through the plate. Hold the heads with the slim spanner.
8. The fork should turn 360° by hand without catching. Lift it off for [step 5](#step-5), then refit it for steps [6](#step-6) and [7](#step-7).

**Files for this step:** [P05_Lazy-susan_bearing.step](02_cad/parts_step/P05_Lazy-susan_bearing.step) · [P06_Fork_beam.step](02_cad/parts_step/P06_Fork_beam.step) · [P07_Fork_upright.step](02_cad/parts_step/P07_Fork_upright.step) · [P08_Cap_plate.step](02_cad/parts_step/P08_Cap_plate.step) · [P09_Sleeve.step](02_cad/parts_step/P09_Sleeve.step)

**Full time-lapses** (click to play)

<table>
<tr><td width="25%" valign="top"><a href="04_timelapse_videos/checking-the-sleeves-with-a-pipe.mp4"><img src="04_timelapse_videos/posters/checking-the-sleeves-with-a-pipe.jpg" alt="Checking the sleeves with a long pipe"></a><br><sub>▶ Checking the sleeves with a long pipe (39 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/drilling-a-clamped-plate.mp4"><img src="04_timelapse_videos/posters/drilling-a-clamped-plate.jpg" alt="Drilling a clamped plate"></a><br><sub>▶ Drilling a clamped plate (27 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/drilling-on-the-pillar-drill.mp4"><img src="04_timelapse_videos/posters/drilling-on-the-pillar-drill.jpg" alt="Drilling on the pillar drill"></a><br><sub>▶ Drilling on the pillar drill (38 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/turning-the-lazy-susan-bearing.mp4"><img src="04_timelapse_videos/posters/turning-the-lazy-susan-bearing.jpg" alt="Turning the lazy-susan bearing"></a><br><sub>▶ Turning the lazy-susan bearing (6 s)</sub></td></tr>
</table>


[Back to the contents](#contents)

<a id="step-5"></a>

## Step 5: Make the Azimuth Locks

<table>
<tr><td width="50%" valign="top"><a href="images/s13-1.jpg"><img src="images/s13-1.jpg" alt="The two lock screws with welded handles"></a><br><sub>The two lock screws with welded handles</sub></td><td width="50%"></td></tr>
</table>

**Safety:** grind the zinc plating off the bolt head and nut faces before welding, and weld with fume extraction or outdoors. Zinc fumes cause metal fume fever.

Each lock is a fully threaded M10 × 150 screw with 110 mm of Ø16 tube welded across its head as a T-handle. It screws through an M10 nut welded on the fork beam; its rubber tip presses on the turntable plate. A washer on each screw, at the top between handle and nut, stopped our fork rocking (not in the photo).

1. Run an M10 bolt down through the nut into the Ø10.5 hole, tack the nut to the top of the beam, take the bolt out and finish the weld. Keep spatter off the threads.
2. With the fork off the bearing, run each screw down until about 10 mm shows below the beam and push the 8 mm rubber tip on, then wind it up against the beam. With the fork bolted back on, the tip should clear the plate by 4 mm.

Screw both down to hold the azimuth; back off a turn to release. How hard? Each tip should push with at most half the 215 N resting on the bearing, or you start to lift the fork. That is 108 N, or an 11 N push on the handle. With μ = 0.76 again, the two tips then hold 2 × 108 × 0.76 × 0.13 m = 21 N·m, a 71 N shove 0.30 m from the centre, or 14 N·m if primer lowers μ to 0.5 ([calculations PDF](06_reports/BOSE-mount-calculations.pdf), section 7).

**Files for this step:** [P16_Lock_screw_M10x150.step](02_cad/parts_step/P16_Lock_screw_M10x150.step) · [P17_Lock_handle.step](02_cad/parts_step/P17_Lock_handle.step) · [P18_Rubber_tip.step](02_cad/parts_step/P18_Rubber_tip.step) · [P19_Weld_nut_M10.step](02_cad/parts_step/P19_Weld_nut_M10.step)


[Back to the contents](#contents)

<a id="step-6"></a>

## Step 6: Turn the Axles, Fit the Bushes and Handles

<table>
<tr><td width="50%" valign="top"><a href="images/s14-1.jpg"><img src="images/s14-1.jpg" alt="Setting the lathe change gears to cut the 1-inch BSP thread"></a><br><sub>Setting the lathe change gears to cut the 1-inch BSP thread</sub></td><td width="50%" valign="top"><a href="images/s14-2.jpg"><img src="images/s14-2.jpg" alt="Drawing D09: axle"></a><br><sub>Drawing D09: axle</sub></td></tr>
</table>

**Safety:** at the lathe, wear safety glasses, no gloves or loose sleeves, tie back long hair, and support the outer end with a tailstock centre that seats in the pipe bore.

1. **Axles.** Cut two 380 mm lengths of 1-inch pipe. Ours was an ugly, rusty pipe from the scrap pile, and truing it and cutting the thread took about 6 hours on the lathe and milling machine.
   - (a) Turn the outside true, but keep the outer 25 mm, where the thread goes, at Ø33.62 mm or more.
   - (b) Turn the bush seat to Ø33.1 mm, from 145 to 255 mm from the inner end ([D09](03_drawings/sheets/D09-P11-axle.jpg)), and scribe a ring at 145 mm. The grip test sets the final size, between 33.0 and 33.1 mm.
   - (c) Cut the 1-inch BSP taper thread on the outer 25 mm: ISO 7-1 R 1, 11 threads per inch, taper 1:16 on diameter (taper attachment or die). The [full report](06_reports/BOSE-mount-full-report.pdf) has the thread depth and gauge plane. Trial-fit it in your tee.
2. **Handles.** A 1-inch GI tee comes threaded on all three ports. To save time, we threaded no stubs: we just welded a 100 mm stub of 1-inch GI pipe to each of the two handle ports (drawing [D10](03_drawings/sheets/D10-P13-handle-pipe.jpg)). Grind the zinc off first ([step 5](#step-5) safety). Only the axle needs a thread, to screw into the third port and make a balanced T.
3. **Trial fit.** Tape over the thread so it doesn't cut the rubber, slide two bushes onto each axle's seat, and push axle and bushes into the sleeve together, from inside the fork. Each axle should turn by hand with steady resistance and no play.
4. **Grip test.** With the horn off, screw on a tee handle and hold its stubs level. Hang a mass from one stub, 125 mm from the axle, and run a cord from the same distance along the other stub straight up over a pulley to an equal mass. The two pulls twist the axle without loading it, so the test reads the fit alone. These limits come from calculation; the grip roughly matches our mount.
   - Pass: each axle holds with 0.80 kg on each side (1.96 N·m) and turns with 2.25 kg on each side (5.5 N·m). The two axles together then give 3.9 to 11 N·m, inside the 3.7 to 11 N·m that [Holding the Horn Without a Brake](05_design_notes_and_math/README.md#step-6) asks for.
   - Won't turn at 2.25 kg: take 0.02 mm off the diameter and try again, never below Ø33.0.
   - Turns at 0.80 kg: new bushes or a fatter axle.
   - Test at about the temperature you will observe in, because the grip falls as rubber cools.

Then take the axles and bushes out for [step 7](#step-7).

**Files for this step:** [P10_Rubber_bush.step](02_cad/parts_step/P10_Rubber_bush.step) · [P11_Axle.step](02_cad/parts_step/P11_Axle.step) · [P12_GI_tee_1_inch.step](02_cad/parts_step/P12_GI_tee_1_inch.step) · [P13_Handle_stub.step](02_cad/parts_step/P13_Handle_stub.step)


[Back to the contents](#contents)

<a id="step-7"></a>

## Step 7: Make the Horn Brackets

<table>
<tr><td width="50%" valign="top"><a href="images/s15-1.jpg"><img src="images/s15-1.jpg" alt="The channel welded to the axle and to its wedge plate on the horn"></a><br><sub>The channel welded to the axle and to its wedge plate on the horn</sub></td><td width="50%" valign="top"><a href="images/s15-5.jpg"><img src="images/s15-5.jpg" alt="Wedge plate with its channel set in place"></a><br><sub>Wedge plate with its channel set in place</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s15-2.jpg"><img src="images/s15-2.jpg" alt="A channel bracket, showing its tapered flange"></a><br><sub>A channel bracket, showing its tapered flange</sub></td><td width="50%" valign="top"><a href="images/s15-3.jpg"><img src="images/s15-3.jpg" alt="Drawing D11: channel bracket"></a><br><sub>Drawing D11: channel bracket</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s15-4.jpg"><img src="images/s15-4.jpg" alt="Drawing D12: wedge plate"></a><br><sub>Drawing D12: wedge plate</sub></td><td width="50%"></td></tr>
</table>

**Safety:** wear the [step 3](#step-3) welding gear, and support the horn whenever its bolts are out. Earth the part you are tacking, so no current crosses the horn, sleeves or bearing.

Each bracket is a 70 mm length of channel welded to a 3 mm wedge plate (drawings [D11](03_drawings/sheets/D11-P14-channel-bracket.jpg) and [D12](03_drawings/sheets/D12-P15-wedge-plate.jpg)). The channel is welded to the inner end of the axle. The plate's two ears bolt to the horn's corner flanges at holes 7 and 8 (counted from the throat), 4 × M8 × 25 a side, in place of the seam bolts.

The angles come from the horn. Its sides slope at arctan(169.35/658) = 14.4°, so the channel's flanges taper from 40 mm to 40 − 70 tan 14.4° = 22 mm to keep the axle square to the horn. Two sloping sides meet at a corner angle D with cos(180° − D) = sin² 14.4°, so D = 93.55° and each ear bends by half of it, 46.8°.

For axles that line up, weld in this order:

1. Cut both plates and bend their ears ([D12](03_drawings/sheets/D12-P15-wedge-plate.jpg)). Mark their holes through from the horn and drill them; ours had to be opened by 1 mm. Bolt them to the horn, 303 mm edge towards the aperture, washers on the aluminium side, 4 N·m.
2. Tack each channel to its plate as [D12](03_drawings/sheets/D12-P15-wedge-plate.jpg) shows, with the axle line midway between holes 7 and 8. Unbolt the plates and finish the welds off the horn, at 100 to 130 A.
3. Pass each axle through its sleeve from inside the fork, bolt the plates back on and support the horn.
4. Centre each axle with three packers at 120° in each end of both sleeves, twelve in all, ground from 5 mm offcuts to 0.05 mm less than the gap (about 4.9 mm, by calculation).
5. Check that the ring scribed at 145 mm sits 0–10 mm inboard of each sleeve, then tack each axle to its channel.
6. Take out the packers and check that the horn swings freely. Unbolt it, slide each axle and bracket out, and weld axle to channel with a 3 mm fillet all round. Refit both with their bushes; they should turn as they did in [step 6](#step-6).

The horn team's original DWGs are [here](03_drawings/horn_team_originals); where they differ, follow [D11](03_drawings/sheets/D11-P14-channel-bracket.jpg) and [D12](03_drawings/sheets/D12-P15-wedge-plate.jpg).

**Files for this step:** [P14_Channel_bracket.step](02_cad/parts_step/P14_Channel_bracket.step) · [P15_Wedge_plate.step](02_cad/parts_step/P15_Wedge_plate.step) · [horn-bracket-wedge-plate.dwg](03_drawings/horn_team_originals/horn-bracket-wedge-plate.dwg) · [horn-bracket-channel-70x70.dwg](03_drawings/horn_team_originals/horn-bracket-channel-70x70.dwg)


[Back to the contents](#contents)

<a id="step-8"></a>

## Step 8: Clean and Paint

<table>
<tr><td width="50%" valign="top"><a href="images/s16-1.gif"><img src="images/s16-1.gif" alt="Buffing rust off the welded base"></a><br><sub>Buffing rust off the welded base</sub></td><td width="50%" valign="top"><a href="images/s16-2.gif"><img src="images/s16-2.gif" alt="Priming the legs"></a><br><sub>Priming the legs</sub></td></tr>
</table>

**Safety:** wear glasses, gloves and ear defenders when buffing, and keep the guard on the grinder. Prime in a ventilated space, and if you spray, wear a respirator with organic-vapour cartridges.

Buff with a flap disc and prime the same day. We didn't. We would get the base down to bright metal, then exams came, everyone got busy, and it rusted again. That happened about three times.

Take the fork and bearing off before you buff. Mask the sleeve bores, bush seats, bearing seats and threads before you prime.

**Full time-lapses** (click to play)

<table>
<tr><td width="25%" valign="top"><a href="04_timelapse_videos/priming-1.mp4"><img src="04_timelapse_videos/posters/priming-1.jpg" alt="Priming, 1"></a><br><sub>▶ Priming, 1 (31 s)</sub></td><td width="25%" valign="top"><a href="04_timelapse_videos/priming-2.mp4"><img src="04_timelapse_videos/posters/priming-2.jpg" alt="Priming, 2"></a><br><sub>▶ Priming, 2 (20 s)</sub></td></tr>
</table>


[Back to the contents](#contents)

<a id="step-9"></a>

## Step 9: Put It Together and Balance It

<table>
<tr><td width="50%" valign="top"><a href="images/s17-1.jpg"><img src="images/s17-1.jpg" alt="The assembled telescope, horn pointing straight up"></a><br><sub>The assembled telescope, horn pointing straight up</sub></td><td width="50%" valign="top"><a href="images/s17-2.gif"><img src="images/s17-2.gif" alt="A fit-up without the waveguide box: turning the horn in elevation on its rubber bushes"></a><br><sub>A fit-up without the waveguide box: turning the horn in elevation on its rubber bushes</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s17-3.jpg"><img src="images/s17-3.jpg" alt="PTFE tape on a tee handle"></a><br><sub>PTFE tape on a tee handle</sub></td><td width="50%"></td></tr>
</table>

1. On a level floor, refit the bearing and fork, and tighten the four ring nuts and two fork nuts to 2.0 N·m, about a 13 N pull on a 150 mm spanner. Spirit-level the turntable plate all round: it must be level within 2 mm in 130 mm (0.9°). If not, pack under a foot.
2. Tape the threads, slide two bushes onto each axle's seat, and push each axle into its sleeve from inside the fork, thread end first, as in [step 6](#step-6).
3. Turn both wedge plates to the same tilt, lower the horn between them throat first, and bolt it at holes 7 and 8. Have a helper hold it until all eight bolts are in.
4. Peel that tape off, then screw on the tee handles with PTFE tape on the threads.
5. Tilt the horn to a few angles and let go. We had planned a stopper for ours, but the first time we mounted the horn it just stayed where we left it.

If yours creeps towards one end, the balance point is on that side. A mass mₛ fixed at a distance s on the other side cancels an error e when mₛ s = mₕ e. For example, to bring a horn back by 35 mm, mₛ s = 7.5 × 0.035 = 0.26 kg·m: about 0.9 kg, 0.30 m from the axle.

**To take it apart:** unbolt the wedge plates and lift the horn out, back off both locks, take the two nuts off the fork beam, and lift the fork (about 14 kg) straight off. Reassemble in reverse.

Faults we only found in use:

- The fork rocked about 5° on its bearing. The lock-screw washers stopped it.
- The tee handles worked loose until we used PTFE tape.
- The first lock screws were too short, so [step 5](#step-5) uses 150 mm ones.
- A replacement bush was slightly oversize, so we ground its outside until it pushed in.

**Files for this step:** [P20_Bolt_M8x25.step](02_cad/parts_step/P20_Bolt_M8x25.step) · [P21_Bolt_M8x65.step](02_cad/parts_step/P21_Bolt_M8x65.step) · [P22_Nut_M8.step](02_cad/parts_step/P22_Nut_M8.step) · [P23_Washer_M8.step](02_cad/parts_step/P23_Washer_M8.step)


[Back to the contents](#contents)

<a id="step-10"></a>

## Step 10: Point It at the Sky

<table>
<tr><td width="50%" valign="top"><a href="images/s18-1.jpg"><img src="images/s18-1.jpg" alt="The horn tilted over in elevation"></a><br><sub>The horn tilted over in elevation</sub></td><td width="50%" valign="top"><a href="images/s18-2.jpg"><img src="images/s18-2.jpg" alt="Fig. 9. Altitude and azimuth of three hydrogen-line targets from Ahmedabad"></a><br><sub>Fig. 9. Altitude and azimuth of three hydrogen-line targets from Ahmedabad</sub></td></tr>
<tr><td width="50%" valign="top"><a href="images/s18-3.jpg"><img src="images/s18-3.jpg" alt="Fig. 10. The mount aimed at (a) the galactic centre and (b) Cygnus, each as it crosses the north–south line (Eq. 11); drawn in Python from the Fusion part meshes."></a><br><sub>Fig. 10. The mount aimed at (a) the galactic centre and (b) Cygnus, each as it crosses the north–south line (Eq. 11); drawn in Python from the Fusion part meshes.</sub></td><td width="50%" valign="top"><a href="images/s18-4.jpg"><img src="images/s18-4.jpg" alt="Fig. 11. Monte Carlo of hand pointing: (a) share of pointings within a given error; (b) each error source alone"></a><br><sub>Fig. 11. Monte Carlo of hand pointing: (a) share of pointings within a given error; (b) each error source alone</sub></td></tr>
</table>

**Result:** in simulated hand pointing, 95 % of tries land within 1.9°, losing 1.2 % of the signal.

A sky map gives you declination δ and right ascension, the sky's latitude and longitude. The mount needs altitude (angle above the horizon) and azimuth (compass direction). From latitude φ, the conversion [[11]](#ref-11) is

```math
\sin(\text{alt}) = \sin\delta\,\sin\varphi + \cos\delta\,\cos\varphi\,\cos H \qquad (11)
```

```math
\text{Az} = \mathrm{atan2}\left(-\sin H\cos\delta,\ \sin\delta\cos\varphi - \cos\delta\,\sin\varphi\,\cos H\right) \qquad (12)
```

where the hour angle H is local sidereal time minus right ascension, at 15° per hour. Planetarium apps show sidereal time.

**Example.** The galactic centre is at right ascension 17 h 46 min, δ = −28.9°, and Ahmedabad is at φ = 23.03° N.
- When it is due south (H = 0), sin(alt) = −0.189 + 0.806 = 0.617, so alt = 38.1° (Fig. 10).
- Two hours later (H = 30°), alt = 30.6° and Az = atan2(−0.438, −0.741) = 210.6°, south-south-west. An ordinary arctan would drop both minus signs and send you north-north-east.

Fig. 9 follows this and two more targets, Cygnus and the anticentre, the part of the Milky Way opposite its centre. Together they need altitudes up to 84° and 310° of azimuth, and the mount reaches all of it.

**To aim:** hold a straight edge top to bottom across the aperture with a clinometer on it; the altitude is 90° minus its reading. For azimuth, mark the target's bearing on the floor with a compass, a couple of metres from the steel and corrected for magnetic declination, and turn the fork until the horn lies over the line. The sky moves up to 15° an hour, so re-point every 10 minutes or so.

How far off would you be? We simulated 180,000 pointings, each with random errors in the compass (±2°), the lining up by eye and the clinometer (±0.5° each), and the build itself (±0.5° squareness of axle and horn, up to 0.88° of tilt). Half land within 0.78° and 95 % within 1.9° (Fig. 11). Even with every error at its worst at once, the miss is 3.4°, a 3.7 % loss. The compass is the biggest source.


[Back to the contents](#contents)

<a id="step-11"></a>

## Step 11: Results

<table>
<tr><td width="50%" valign="top"><a href="images/s19-1.jpg"><img src="images/s19-1.jpg" alt="The team, our supervisors and the workshop staff with the finished mount"></a><br><sub>The team, our supervisors and the workshop staff with the finished mount</sub></td><td width="50%" valign="top"><a href="images/s19-2.jpg"><img src="images/s19-2.jpg" alt="Table VIII. Requirements and results"></a><br><sub>Table VIII. Requirements and results</sub></td></tr>
</table>

One person can now loosen two screws, swing the fork round, tilt the horn and walk away. The old stand needed two or three. The math gave us the five legs, and the plumb line showed us what the math had left out.

We got all five things we wanted (Table VIII). The cost is a rough figure: apart from the horn, which an outside vendor made from the CAD files we gave them, everything came to under ₹5,000, about US$55, or less than a tenth of a ready-made mount for this kind of weight, about €569 [[17]](#ref-17). Most of our steel was scrap, so yours may cost more.

There is room to improve. The fork is far stronger than it needs to be, so thinner tube would probably do. A screw foot on one leg would stop it rocking on a bad floor, and angle scales would let us measure the pointing error. The receiver comes next, in Phase IV, and then first light with this horn.

This project is open source, and the licences are in [LICENSE](LICENSE). If you build one, or put a different antenna on it, please open an issue with a photo, or post an I Made It on [the Instructable](https://www.instructables.com/Why-Five-Legs-Math-That-Keeps-Our-Radio-Telescope-/).

**Files for this step:** [LICENSE.txt](LICENSE)


[Back to the contents](#contents)


## References

<a id="ref-1"></a>[1] M. Trivedi, S. Choudhury, K. D. Joshi, and A. Mhaske, "The first Bose Horn Antenna RAdio Telescope (BHARAT) at Ahmedabad University," poster, 2025, doi: 10.13140/RG.2.2.36264.94723.

<a id="ref-2"></a>[2] Ahmedabad University, "Setting up a Radio Telescope (BOSE antenna) at Ahmedabad University – Phase I," Undergraduate Research Programme. [Online]. Available: https://ahduni.edu.in/academics/schools-centres/school-of-arts-and-sciences/physics-at-ahmedabad-university/undergraduate-research-programme/setting-up-a-radio-telescope-bose-antenna-at-ahmedabad-university-phase-i/

<a id="ref-3"></a>[3] geotek, "Mini-Dob Telescope Mount," Instructables, Aug. 2017. [Online]. Available: https://www.instructables.com/Mini-Dob-Telescope-Mount/

<a id="ref-4"></a>[4] diyguypt, "Automated Radio Telescope," Instructables, May 2020. [Online]. Available: https://www.instructables.com/Automated-Radio-Telescope/

<a id="ref-5"></a>[5] nschreiber0813, "How to Make a Radio Telescope From Household Materials," Instructables, Feb. 2021. [Online]. Available: https://www.instructables.com/How-to-Make-a-Radio-Telescope-From-Household-Mater/

<a id="ref-6"></a>[6] P. Wade, "Electromagnetic horn antennas," ch. 2 in *The W1GHZ Online Microwave Antenna Book*, 1998. [Online]. Available: https://www.w1ghz.org/antbook/chap2.pdf

<a id="ref-7"></a>[7] SKF, "Estimation of the frictional moment," in *General Catalogue*, Cat. 5000 E, 2003, p. 88. [Online]. Available: https://web.iitd.ac.in/~jpkhatait/MCL211/skf.pdf

<a id="ref-8"></a>[8] MSC Software, "Material contact properties table," *MSC.ADAMS 2005 r2 Online Help*, 2005. [Online]. Available: https://atc.sjf.stuba.sk/files/mechanika_vms_ADAMS/Contact_Table.pdf

<a id="ref-9"></a>[9] Miller Electric Mfg., "Buying your first welder: a practical, informative guide for do-it-yourselfers," 2025. [Online]. Available: https://www.millerwelds.com/en-US/resources/knowledge-hub/welding-basics/buying-your-first-welder-a-practical-informative-guide-for-doityourselfers

<a id="ref-10"></a>[10] Hobart Welding Products, "Guidelines for gas tungsten arc welding (GTAW)," Form 215994 F, 2018. [Online]. Available: https://contenthub.itwwelding.com/api/public/content/hobart-welding-products/flyer-brochure/3bacc2-215994f_hob.pdf

<a id="ref-11"></a>[11] J. Meeus, *Astronomical Algorithms*, 2nd ed. Richmond, VA, USA: Willmann-Bell, 1998, ch. 13.

<a id="ref-12"></a>[12] S. F. Hoerner, *Fluid-Dynamic Drag*, Brick Town, NJ, USA: Hoerner, 1965.

<a id="ref-13"></a>[13] American Welding Society, *Structural Welding Code—Steel*, AWS D1.1/D1.1M:2020. Miami, FL, USA: AWS, 2020.

<a id="ref-14"></a>[14] H. I. Ewen and E. M. Purcell, "Observation of a line in the galactic radio spectrum," *Nature*, vol. 168, p. 356, 1951.

<a id="ref-15"></a>[15] A. N. Gent, "On the relation between indentation hardness and Young's modulus," *Transactions of the Institution of the Rubber Industry*, vol. 34, pp. 46–57, 1958.

<a id="ref-16"></a>[16] A. A. Mhaske, J. Bagchi, B. C. Joshi, J. Jacob, and Paul K. T., "A Bose horn antenna radio telescope (BHARAT) design for 21 cm hydrogen line experiments for radio astronomy teaching," *American Journal of Physics*, vol. 90, no. 12, p. 948, 2022, doi: 10.1119/5.0065381; arXiv:2208.06070.

<a id="ref-17"></a>[17] Omegon, "Twinmaster AZ mount with stainless steel tripod" (rated load 13 kg, €569), Astroshop, accessed Dec. 30, 2026. [Online]. Available: https://www.astroshop.eu/alt-azimuth-without-goto/omegon-twinmaster-az-mount-with-stainless-steel-tripod/p,49742

Web sources accessed 28 Dec. 2026.

Web sources accessed 28 Dec. 2026 unless a date is given.

## Credits

This was Phase III of the BOSE Antenna project, an Undergraduate Research Programme at Ahmedabad University.
- Mount: Naman, Uday and Muhammed. Naman (mount) also worked out the leg-count study in [Why five legs?](05_design_notes_and_math/README.md#step-3).
- Horn and brackets: Hiya, Vasundhara and Naman (horn).
- Supervisors: Prof. Samyaday and Prof. Keyur.
- Workshop: Lakshman sir, and Param, who taught us TIG.
- Horn drawings: Shreesh.
- The Phase I team, who set up the first telescope and built its mount: Yash, Manya, Krisha, Maitri and Bhishmadevsinh.

## Licence and help

Text, photos, videos, drawings and CAD are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and code is MIT: build it, change it, share it and sell it, as long as you give credit and share your version of the design under the same licence. See [LICENSE](LICENSE).

**Stuck, or built one?** Open an [issue](https://github.com/notnamansinha/BOSE/issues). [CONTRIBUTING.md](CONTRIBUTING.md) says what helps most.
