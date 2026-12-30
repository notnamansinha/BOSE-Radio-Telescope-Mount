[1. Understand](1-understand.md) → **2. Get ready** → [3. Build](3-build.md) → [4. Point it](4-point-it.md) → [5. Results](5-results.md)  |  [Home](../README.md)

# 2. Get ready

Buy the parts, collect the steel and download the drawings.

**Before you start:** you need TIG and stick welders, a cut-off saw, a pillar drill, a lathe and a milling machine, or a workshop that has them. Expect about 12 hours of welding and 6 of machining. If you have never TIG welded, learn from someone who has, as we did.

**Not building for our horn?** Open the [sizing calculator](../math/BOSE-mount-sizing-calculator.csv) first and change the leg length to suit your antenna.

<a href="../images/00-3.jpg"><img src="../images/00-3.jpg" alt="Exploded view with part names"></a>

## Supplies

Lengths are net, so allow extra for saw cuts. For the full list, part by part, with quantities, cut sizes, drawings and CAD, open the **[parts index](../parts/README.md)**.

### Steel
- 50 × 50 × 2 mm square tube (SHS), 6.15 m
- 5 mm mild steel plate: Ø330 and Ø110 discs, two 100 × 70 mm caps, and offcuts for the packers ([step 15](3-build.md#step-15))
- Ø50 mm round bar, 200 mm
- Pipe, 53 mm OD × 5 mm wall, 200 mm (two sleeves)
- 1-inch nominal-bore steel pipe, 33.7 mm OD × 2.6 mm wall, 760 mm plus extra for facing (two axles)
- Ø16 × 2 mm tube, 220 mm (two lock handles)
- 70 × 40 × 3 mm channel, 140 mm, and 3 mm sheet for two 303/255 × 95 mm wedge plates (brackets)

### Bought parts
- The horn, 7.5 kg ([step 2](1-understand.md#step-2)), or your own antenna
- Lazy-susan bearing, 120 mm square × 12 mm, ball race ≤ Ø65 mm, rated ≥ 100 kg ([D04](../drawings/sheets/D04-P04-turntable-plate.jpg), [parts index](../parts/README.md#bearing))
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
- Straight bar or pipe, 950 mm or longer, a close sliding fit in the 43 mm sleeves ([step 12](3-build.md#step-12))
- Two 0.80 kg and two 2.25 kg masses (water bottles will do), cord and a pulley ([step 14](3-build.md#step-14))
- Rope, string and a heavy weight ([step 7](1-understand.md#step-7)), clinometer and compass ([step 18](4-point-it.md#step-18))
- Auto-darkening helmet, leather gloves, safety glasses, face shield, ear defenders, closed shoes, respirator

### Software
- Autodesk Fusion, and Python 3 with NumPy, SciPy, Matplotlib and ReportLab if you want to rerun the math

<a id="step-8"></a>

## Step 8: CAD Model, Drawings and Files

<table>
<tr><td width="50%" valign="top"><a href="../images/s08-1.jpg"><img src="../images/s08-1.jpg" alt="The as-built model in Fusion, one component per part number"></a><br><sub>The as-built model in Fusion, one component per part number</sub></td><td width="50%" valign="top"><a href="../images/s08-2.jpg"><img src="../images/s08-2.jpg" alt="Our V5 design on screen in Fusion, before the build changed it"></a><br><sub>Our V5 design on screen in Fusion, before the build changed it</sub></td></tr>
</table>

We designed the mount in Autodesk Fusion, and used it again after the build for the as-built parts, the mass and centre of mass ([step 4](1-understand.md#step-4)), the stress study ([step 5](1-understand.md#step-5)) and the horn's balance ([step 7](1-understand.md#step-7)). [BoseMountParts.py](../cad/fusion_scripts/BoseMountParts/BoseMountParts.py) builds all 23 parts in it and exports the STEP files. The CAD simplifies the axle, tee, wedge plate, sleeves and bearing; where it differs, follow the drawings. The [full report](../reports/BOSE-mount-full-report.pdf) has every derivation and workshop detail.

| You want | Open |
|---|---|
| To cut and weld | [Fabrication drawings, 14 sheets (PDF)](../drawings/BOSE-mount-fabrication-drawings.pdf), or [each sheet as a picture](../drawings/README.md) |
| One part in 3D | [Parts index](../parts/README.md): STEP, plus STL you can turn in the browser |
| The whole mount | [Fusion](../cad/BOSE-mount-assembly.f3d) or [STEP](../cad/BOSE-mount-assembly.step) |
| To change the design | [Fusion scripts](../cad/README.md) with the main sizes as constants at the top |

---

**Next: [3. Build](3-build.md)**
