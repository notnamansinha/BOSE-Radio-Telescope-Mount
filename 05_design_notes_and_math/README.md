[Home](../README.md)

# 05 Design notes and math

**Optional.** You don't need anything here to build the mount. It is why we built it this way, and how to check our numbers. Numbers are calculated unless marked measured.

**On this page:** [The Old Mount and What We Wanted](#step-1) · [How Accurately Does It Have to Point?](#step-2) · [Why Five Legs?](#step-3) · [How Far Can It Lean Before It Tips?](#step-4) · [Is the Frame Strong Enough?](#step-5) · [Holding the Horn Without a Brake](#step-6) · [Our Balance Prediction Was Wrong. Why?](#step-7) · [The Scale Model We Threw Into the Sky](#step-9) · [Running the numbers](#running-the-numbers)

<a id="step-1"></a>

## The Old Mount and What We Wanted

<table>
<tr><td width="50%" valign="top"><a href="../images/s01-2.jpg"><img src="../images/s01-2.jpg" alt="The previous mount with its horn"></a><br><sub>The previous mount with its horn</sub></td><td width="50%" valign="top"><a href="../images/s01-1.jpg"><img src="../images/s01-1.jpg" alt="Star knobs clamping steel on steel"></a><br><sub>Star knobs clamping steel on steel</sub></td></tr>
</table>

The old mount was arc-welded from 50 × 50 mm tube on a square frame. Two screws locked the azimuth, and about eight star knobs clamped the elevation, where a solid rod turned inside a pipe. It moved in jerks, it wobbled, and it couldn't be taken apart.

We wanted five things, checked in Table VIII ([step 11](../README.md#step-11)):

1. One person can point it anywhere in the sky.
2. It holds any elevation without a brake.
3. It stays stable whichever way the horn faces.
4. It comes apart for transport.
5. It costs as little as possible, using scrap steel where we can.

**Full time-lapses** (click to play)

<table>
<tr><td width="25%" valign="top"><a href="../04_timelapse_videos/the-old-mount.mp4"><img src="../04_timelapse_videos/posters/the-old-mount.jpg" alt="A walk round the old mount"></a><br><sub>▶ A walk round the old mount (55 s)</sub></td></tr>
</table>

<a id="step-2"></a>

## How Accurately Does It Have to Point?

<table>
<tr><td width="50%" valign="top"><a href="../images/s02-2.jpg"><img src="../images/s02-2.jpg" alt="The horn and waveguide box, front view"></a><br><sub>The horn and waveguide box, front view</sub></td><td width="50%" valign="top"><a href="../images/s02-1.jpg"><img src="../images/s02-1.jpg" alt="Fig. 1. Received power against pointing error"></a><br><sub>Fig. 1. Received power against pointing error</sub></td></tr>
<tr><td width="50%" valign="top"><a href="../images/s02-3.jpg"><img src="../images/s02-3.jpg" alt="Horn drawing: one of the four flange panels"></a><br><sub>Horn drawing: one of the four flange panels</sub></td><td width="50%" valign="top"><a href="../images/s02-4.jpg"><img src="../images/s02-4.jpg" alt="Flanged, bolted corner seam and bracket"></a><br><sub>Flanged, bolted corner seam and bracket</sub></td></tr>
</table>

**Result:** a 3° pointing error loses only 2.9 % of the signal, so pointing by hand is good enough.

Our horn is an aluminium pyramid, 658 mm long, with a 497 × 398 mm opening (the aperture). It weighs 7.5 kg, and its four panels bolt together along flanged corner seams.

A horn doesn't look at one point in the sky. It sees a patch, and the width of that patch, the half-power beamwidth θₕₚ, sets how carefully you have to aim. The hydrogen line at ν = 1420.4 MHz has a wavelength λ = c/ν = 0.211 m. For an aperture a = 497 mm wide and b = 398 mm high, Kraus's approximations, as given by Wade [[6]](../README.md#ref-6), are

```math
\theta_{HP,H} \approx 67^\circ\,\frac{\lambda}{a} = 28.5^\circ, \qquad \theta_{HP,E} \approx 56^\circ\,\frac{\lambda}{b} = 29.7^\circ \qquad (1)
```

The H-plane runs across the horn's width and the E-plane across its height.

If you miss by an angle θ, a bell-shaped (Gaussian) beam still receives the fraction

```math
P_r(\theta) = \exp\!\left[-4\ln 2\,\left(\frac{\theta}{\theta_{HP}}\right)^2\right] \qquad (2)
```

The 4 ln 2 is there so that Pᵣ is exactly ½ at the edge of the beam, θ = θₕₚ/2. With the mean beamwidth of 29.1°, a 3° error costs 2.9 % of the signal and a 5° error 7.9 % (Fig. 1).


<a id="step-3"></a>

## Why Five Legs?

<table>
<tr><td width="50%" valign="top"><a href="../images/s03-3.jpg"><img src="../images/s03-3.jpg" alt="The support pentagon drawn on our base: every tipping edge is dₘᵢₙ = 0.81 R from the centre"></a><br><sub>The support pentagon drawn on our base: every tipping edge is dₘᵢₙ = 0.81 R from the centre</sub></td><td width="50%" valign="top"><a href="../images/s03-1.jpg"><img src="../images/s03-1.jpg" alt="Fig. 2. Stability of an n-leg base"></a><br><sub>Fig. 2. Stability of an n-leg base</sub></td></tr>
<tr><td width="50%" valign="top"><a href="../images/s03-2.jpg"><img src="../images/s03-2.jpg" alt="Table IV. Stability against leg count"></a><br><sub>Table IV. Stability against leg count</sub></td><td width="50%" valign="top"><a href="../images/s03-4.jpg"><img src="../images/s03-4.jpg" alt="Our first chalkboard sketch of the five legs, 72° apart; dimensions changed later"></a><br><sub>Our first chalkboard sketch of the five legs, 72° apart; dimensions changed later</sub></td></tr>
</table>

**Result:** five legs put the nearest tipping line 14 % farther out than four legs of the same length, and 73 % farther than the old square frame made from the same length of tube.

A base tips about the line joining two neighbouring feet. Put n feet on a circle of radius R. Two neighbours are 2π/n apart, and the perpendicular from the centre to the line between them halves that angle, so the line lies at

```math
d_{min} = R\cos\frac{\pi}{n} \qquad (3)
```

from the centre (Fig. 2a). The horn can face any way, so this shortest distance is the one that matters.

**Try it on paper:** draw a circle of 10 cm radius, space 3, 4, 5 and 6 feet evenly on it, join neighbours and measure from the centre to the nearest line. Eq. (3) predicts 5.0, 7.1, 8.1 and 8.7 cm.

So going from three legs to four gains 41 %, from four to five 14 %, and from five to six only 7 % (Fig. 2b, Table IV). A round base would reach the full R, and five legs already get you 81 % of the way. Four legs do use steel slightly better: four 858 mm legs would match our five with 0.3 m less tube. But that base would be 1.72 m across instead of 1.43 m. A fifth leg keeps the base small, and a sixth adds too little to be worth cutting.

We designed the legs to be 750 mm long, 1.5 times the horn's aperture, so dₘᵢₙ = 0.809 × 0.75 = 0.607 m. The old mount stood on a 700 mm square frame with a cross in it [[1]](../README.md#ref-1). That takes 3.75 m of tube, exactly what our five legs take, but its nearest tipping edge is only 0.350 m out.

Our own legs are still at their 850 mm rough-cut length, to be trimmed to 750 mm. Until then the telescope is steadier: dₘᵢₙ is 0.688 m and it can lean 53.7°.

**Files for this step:** [BOSE-mount-sizing-calculator.csv](../05_design_notes_and_math/BOSE-mount-sizing-calculator.csv) · [BOSE-mount-calculations.pdf](../06_reports/BOSE-mount-calculations.pdf)

To size a mount for your own horn, open [the calculator](BOSE-mount-sizing-calculator.csv) in Excel or Google Sheets and change the inputs; it applies Eqs. (1)–(6) and (8).


<a id="step-4"></a>

## How Far Can It Lean Before It Tips?

<table>
<tr><td width="50%" valign="top"><a href="../images/s04-1.jpg"><img src="../images/s04-1.jpg" alt="Fig. 3. Side view through the weakest direction"></a><br><sub>Fig. 3. Side view through the weakest direction</sub></td><td width="50%"></td></tr>
</table>

**Result:** the telescope can lean 49.3° before it tips.

First, how high is the centre of mass? Fusion gives the mount alone a mass mₘ = 33.4 kg, centred zₘ = 0.3986 m above the floor. The horn, mₕ = 7.5 kg, balances on the axle at zₐ = 1.071 m. Together:

```math
\bar z = \frac{m_m z_m + m_h z_a}{m_m + m_h} = \frac{33.4\times 0.3986 + 7.5\times 1.071}{40.9} = 0.522\ \text{m} \qquad (4)
```

It tips when that point passes over the nearest tipping line (Fig. 3), after leaning through

```math
\theta_{tip} = \arctan\frac{d_{min}}{\bar z} = \arctan\frac{0.607}{0.522} = 49.3^\circ \qquad (5)
```

A sideways push P at axle height does the same when P zₐ = M g dₘᵢₙ, where M = 40.9 kg:

```math
P = \frac{M g\, d_{min}}{z_a} = \frac{40.9\times 9.81\times 0.607}{1.071} = 227\ \text{N} \qquad (6)
```

What about wind? Setting that push equal to the drag on the open horn, ½ ρ v² Cd S, where ρ = 1.2 kg/m³ is the density of air, v the wind speed, S = 0.1977 m² the area of the opening and Cd = 1.2 to 1.4 its drag coefficient [[12]](../README.md#ref-12), gives a steady wind of 133 to 144 km/h. On a smooth floor it would slide first, at 119 to 128 km/h for a foot–floor friction coefficient of 0.45. Gusts, and wind on the frame, lower all of these.

Five feet have one weakness. On an uneven floor the base can rock on three of them until another touches down, so set it on a flat floor or pack under a foot.


<a id="step-5"></a>

## Is the Frame Strong Enough?

<table>
<tr><td width="50%" valign="top"><a href="../images/s05-1.jpg"><img src="../images/s05-1.jpg" alt="Fig. 4. Fusion static stress study: (a) von Mises stress, (b) displacement. Deformed shape exaggerated for display."></a><br><sub>Fig. 4. Fusion static stress study: (a) von Mises stress, (b) displacement. Deformed shape exaggerated for display.</sub></td><td width="50%" valign="top"><a href="../images/s05-2.jpg"><img src="../images/s05-2.jpg" alt="Table V. Structural check"></a><br><sub>Table V. Structural check</sub></td></tr>
</table>

**Result:** yes, by more than 20 times. The frame peaks at 7.75 MPa and the axle at 9.3 MPa, against the 207 MPa at which this steel starts to bend for good, its yield stress (Table V).

We ran a static stress study in Fusion on the base, turntable and fork, with the legs fixed to the floor, gravity on and 75 N pressing down on each sleeve (the short pipe that holds an axle). That 150 N is about 1.2 times the real load. The highest stress is in the fork beam, right beside the turntable (Fig. 4), and the sleeves move most, by 0.205 mm.

We also checked it by hand. Each half of the fork beam is a cantilever sticking out from the bearing, with 106 N at its end (the 75 N plus the upright, cap plate and sleeve) on a 345 mm arm. The beam's own weight adds 1.9 N·m, and the tube's section modulus, its resistance to bending, is 5.91 cm³:

```math
\sigma = \frac{106\ \text{N}\times 0.345\ \text{m} + 1.9\ \text{N·m}}{5.91\ \text{cm}^3} = 6.5\ \text{MPa} \qquad (7)
```

Fusion's peak is 19 % higher, at the corner where the beam meets the bearing. The same sum for the axle, 14.5 N·m on the 1.57 cm³ left after turning the bush seats, gives 9.3 MPa and a safety factor of 22.

To repeat the study, run BoseMountSimModel in Fusion; the settings are in [the CAD folder](../02_cad/README.md).

**Files for this step:** [BoseMountSimModel.py](../02_cad/fusion_scripts/BoseMountSimModel/BoseMountSimModel.py)


<a id="step-6"></a>

## Holding the Horn Without a Brake

<table>
<tr><td width="50%" valign="top"><a href="../images/s06-4.jpg"><img src="../images/s06-4.jpg" alt="The 33 mm rubber bushes for the elevation axle"></a><br><sub>The 33 mm rubber bushes for the elevation axle</sub></td><td width="50%" valign="top"><a href="../images/s06-1.jpg"><img src="../images/s06-1.jpg" alt="Fig. 5. Holding condition of the elevation axis"></a><br><sub>Fig. 5. Holding condition of the elevation axis</sub></td></tr>
<tr><td width="50%" valign="top"><a href="../images/s06-2.jpg"><img src="../images/s06-2.jpg" alt="Fig. 6. Finite-element model of the rubber bushes: (a) the pair in one sleeve, shaded by contact pressure; (b) grip against the squeeze"></a><br><sub>Fig. 6. Finite-element model of the rubber bushes: (a) the pair in one sleeve, shaded by contact pressure; (b) grip against the squeeze</sub></td><td width="50%" valign="top"><a href="../images/s06-3.jpg"><img src="../images/s06-3.jpg" alt="A pillow-block bearing like the ones in our V5 design"></a><br><sub>A pillow-block bearing like the ones in our V5 design</sub></td></tr>
</table>

**Result:** the horn holds at any angle if it balances within 50 mm of the axle and the bushes are a tight fit, with 3.7 to 11 N·m of grip. Ours stays wherever we leave it.

Our V5 design had two pillow-block ball bearings. They put about 3.5 kg at the top of the fork, which was too heavy, so we dropped them and tried rubber bushes alone. We want the horn to stay put, and a ball bearing has almost no friction.

Say the balance point is a distance e off the axle. Gravity then tries to turn the horn with a torque of up to mₕ g e. Friction resists with a torque τ of at most the friction coefficient μ, times the load on the axle Wₐ, times the axle radius r. So the horn holds at every angle (Fig. 5) if

```math
m_h\, g\, e \le \tau = \mu\, W_a\, r \qquad (8)
```

With Wₐ = 125.7 N (the horn and both axle assemblies) and r = 16.5 mm:

- **Ball bearings**, μ ≈ 0.0015 [[7]](../README.md#ref-7): τ = 0.0031 N·m, so the balance would have to be right within 0.04 mm.
- **Rubber on steel**, μ = 0.76 [[8]](../README.md#ref-8): τ = 1.58 N·m, so it can be off by 21 mm.

That is 500 times better, but our finished horn can be up to 33 mm off ([Our Balance Prediction Was Wrong. Why?](#step-7)), so its weight alone isn't enough. The tight fit has to do the whole job: the bushes squeeze the axle and grip it even with no load. To be safe, the fit should hold a 50 mm error, which needs 73.6 N × 0.050 m = 3.68 N·m. Too tight is a problem too, because one person has to turn the horn. A 50 N push on the rim, 0.30 m from the axle, gives 15 N·m, so the [step 6](../README.md#step-6) test keeps the grip under 11 N·m.

How tight is that? We modelled the bushes by finite elements (Fig. 6; bose_mount_simulations.py), for Shore 60–70 A rubber [[15]](../README.md#ref-15). The axle has to be 19–87 μm larger than the bush bore if the rubber slides on the steel, but only 0.3–1.3 μm if it sticks. No bush is moulded that accurately. So don't machine the axle to a size: turn it down until it passes the test.


<a id="step-7"></a>

## Our Balance Prediction Was Wrong. Why?

<table>
<tr><td width="50%" valign="top"><a href="../images/s07-1.jpg"><img src="../images/s07-1.jpg" alt="Fig. 7. Horn balance point along the flange seam"></a><br><sub>Fig. 7. Horn balance point along the flange seam</sub></td><td width="50%" valign="top"><a href="../images/s07-2.jpg"><img src="../images/s07-2.jpg" alt="Table VI. Balance point: models and measurement"></a><br><sub>Table VI. Balance point: models and measurement</sub></td></tr>
<tr><td width="50%" valign="top"><a href="../images/s07-3.jpg"><img src="../images/s07-3.jpg" alt="Trial fit of the horn on its axles in the fork, waveguide box off"></a><br><sub>Trial fit of the horn on its axles in the fork, waveguide box off</sub></td><td width="50%"></td></tr>
</table>

**Result:** we predicted that the horn balances between bolt holes 8 and 9. A plumb line said between 7 and 8, so that's where the axle went.

### What we predicted
Treat the horn as four flat panels of even thickness. Both pairs of sides slope out by the same 169.35 mm, so all four panels have the same slant height, and each one's area is proportional to the sum of its parallel sides. Averaging the four centroids by area gives the balance point's distance z from the narrow end (the throat), as a fraction of the horn's length L:

```math
\frac{z}{L} = \frac{p_1 + 2p_2}{3\,(p_1 + p_2)} = 0.602 \qquad (9)
```

where p₁ = 434.6 mm and p₂ = 1789.4 mm are the perimeters of the throat and the aperture. The corner seam is √(658² + 169.35² + 169.35²) = 700 mm long, so that is 421 mm along it. The bolt holes on each seam are numbered from the throat, and hole k sits at 25 + 54.17(k − 1) mm, which puts 421 mm between hole 8 (404 mm) and hole 9 (458 mm).

### What we measured
Our supervisor insisted on a test before we made the brackets. The waveguide box, which closes the throat, wasn't on yet. We hung the horn from a strong rope with its axis level, hung a weighted string from the same point, and marked where the string crossed the seam. It crossed between holes 7 and 8, at 350 to 404 mm.

### Why they disagreed
The formula only counts four bare panels. The real horn also has flanges down its seams, the bolts in them and a flange round the throat, about 0.9 kg in all, and their weight sits nearer the throat. With those added, our CAD model, still without the box, balances at 57.4 % of the length, or 402 mm along the seam. That is only 19 mm from the first answer, but it lands just inside hole 8, on the side where the plumb line put it (Fig. 7, Table VI). It is a close call: the real horn is 1.9 kg heavier than our model, and that extra weight could put it anywhere from 387 to 407 mm.

### Then the waveguide box went on
The box weighs only 0.7 kg, but it hangs behind the throat, so it pulls the balance point back towards it. With the box, our Fusion model weighs 5.6 kg and balances at 48.5 %. The real horn weighs 7.5 kg, and we don't know where the extra 1.9 kg sits. If it is centred at a fraction fₓ, the finished horn balances at

```math
f = \frac{5.6\times 0.485 + 1.9\,f_x}{7.5} \qquad (10)
```

With fₓ between 0.50 (mid-seam) and 0.602 (thicker sheet), f comes to 48.9–51.5 %, or 342 to 360 mm along the seam.

### Where the axle went
A bracket can only sit midway between two holes. Holes 7 and 8 put the axle at 377 mm. Measured along the horn's axis, that is at most 25 mm from the balance point the plumb line gave. By calculation, it is 16 to 33 mm from the finished horn's. Between holes 8 and 9 it would have been 67 to 84 mm off, past the 50 mm the bushes are meant to hold ([Holding the Horn Without a Brake](#step-6)). If you build one, hang the horn with everything fitted, box included.

**Files for this step:** [R01_Horn_reference.step](../02_cad/parts_step/R01_Horn_reference.step)


<a id="step-9"></a>

## The Scale Model We Threw Into the Sky

<table>
<tr><td width="50%" valign="top"><a href="../images/s09-3.jpg"><img src="../images/s09-3.jpg" alt="After about 5 minutes of landings, the hub joint cracked open"></a><br><sub>After about 5 minutes of landings, the hub joint cracked open</sub></td><td width="50%" valign="top"><a href="../images/s09-1.jpg"><img src="../images/s09-1.jpg" alt="The arc-welded scale model on the field where we tested it"></a><br><sub>The arc-welded scale model on the field where we tested it</sub></td></tr>
<tr><td width="50%" valign="top"><a href="../images/s09-2.jpg"><img src="../images/s09-2.jpg" alt="The scale-model strips, cut and laid out before welding"></a><br><sub>The scale-model strips, cut and laid out before welding</sub></td><td width="50%"></td></tr>
</table>

Before cutting the real legs we arc-welded a small five-leg star from scrap strip. To test it we basically just threw it into the sky, again and again. It was reckless of us, so don't copy it. After about 5 minutes a joint at the hub, where all five pieces crowd together, cracked open.

That was when we decided to TIG weld the real base, because we wanted it to be very strong. None of us were professionals. Param was the only one who knew TIG, and we learned from him.

**Full time-lapses** (click to play)

<table>
<tr><td width="25%" valign="top"><a href="../04_timelapse_videos/scale-model-grinding-1.mp4"><img src="../04_timelapse_videos/posters/scale-model-grinding-1.jpg" alt="Grinding the scale model, 1"></a><br><sub>▶ Grinding the scale model, 1 (19 s)</sub></td><td width="25%" valign="top"><a href="../04_timelapse_videos/scale-model-grinding-2.mp4"><img src="../04_timelapse_videos/posters/scale-model-grinding-2.jpg" alt="Grinding the scale model, 2"></a><br><sub>▶ Grinding the scale model, 2 (27 s)</sub></td><td width="25%" valign="top"><a href="../04_timelapse_videos/scale-model-throwing-1.mp4"><img src="../04_timelapse_videos/posters/scale-model-throwing-1.jpg" alt="Throwing the scale model, 1 (don't copy this)"></a><br><sub>▶ Throwing the scale model, 1 (don't copy this) (7 s)</sub></td><td width="25%" valign="top"><a href="../04_timelapse_videos/scale-model-throwing-2.mp4"><img src="../04_timelapse_videos/posters/scale-model-throwing-2.jpg" alt="Throwing the scale model, 2 (don't copy this)"></a><br><sub>▶ Throwing the scale model, 2 (don't copy this) (9 s)</sub></td></tr>
</table>

<a id="running-the-numbers"></a>

## Running the numbers

To size a mount for your own antenna without any code, open [BOSE-mount-sizing-calculator.csv](BOSE-mount-sizing-calculator.csv) in Excel or Google Sheets and change column B.

To rerun everything, with Python 3.10 or newer:

```
cd 05_design_notes_and_math
pip install -r requirements.txt
python run_all.py
```

It takes about a minute, recomputes every result and compares it with [expected_numbers.json](expected_numbers.json).

| File | What it does |
|---|---|
| [run_all.py](run_all.py) | runs everything and checks the results |
| [bose_mount_math.py](bose_mount_math.py) | the main results, figures and tables |
| [bose_mount_simulations.py](bose_mount_simulations.py) | the rubber-bush model and the simulated pointings |
| [bose_mount_calculations.py](bose_mount_calculations.py) | writes the calculations PDF |
| [bose_mount_drawings.py](bose_mount_drawings.py) | redraws the fabrication sheets |
| [ieee_style.py](ieee_style.py) | the plot and table style |
| [bom.txt](bom.txt), [fea_results.txt](fea_results.txt) | masses from the Fusion model and the stress-study results |
