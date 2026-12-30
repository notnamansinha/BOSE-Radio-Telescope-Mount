[1. Understand](1-understand.md) → [2. Get ready](2-get-ready.md) → [3. Build](3-build.md) → **4. Point it** → [5. Results](5-results.md)  |  [Home](../README.md)

# 4. Point it at the sky

Turn a sky position into an altitude and an azimuth, then set them by hand.

<a id="step-18"></a>

## Step 18: Point It at the Sky

<table>
<tr><td width="50%" valign="top"><a href="../images/s18-1.jpg"><img src="../images/s18-1.jpg" alt="The horn tilted over in elevation"></a><br><sub>The horn tilted over in elevation</sub></td><td width="50%" valign="top"><a href="../images/s18-2.jpg"><img src="../images/s18-2.jpg" alt="Fig. 9. Altitude and azimuth of three hydrogen-line targets from Ahmedabad"></a><br><sub>Fig. 9. Altitude and azimuth of three hydrogen-line targets from Ahmedabad</sub></td></tr>
<tr><td width="50%" valign="top"><a href="../images/s18-3.jpg"><img src="../images/s18-3.jpg" alt="Fig. 10. The mount aimed at (a) the galactic centre and (b) Cygnus, each as it crosses the north–south line (Eq. 11); drawn in Python from the Fusion part meshes."></a><br><sub>Fig. 10. The mount aimed at (a) the galactic centre and (b) Cygnus, each as it crosses the north–south line (Eq. 11); drawn in Python from the Fusion part meshes.</sub></td><td width="50%" valign="top"><a href="../images/s18-4.jpg"><img src="../images/s18-4.jpg" alt="Fig. 11. Monte Carlo of hand pointing: (a) share of pointings within a given error; (b) each error source alone"></a><br><sub>Fig. 11. Monte Carlo of hand pointing: (a) share of pointings within a given error; (b) each error source alone</sub></td></tr>
</table>

**Result:** in simulated hand pointing, 95 % of tries land within 1.9°, losing 1.2 % of the signal.

A sky map gives you declination δ and right ascension, the sky's latitude and longitude. The mount needs altitude (angle above the horizon) and azimuth (compass direction). From latitude φ, the conversion [[11]](5-results.md#ref-11) is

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


---

**Next: [5. Results](5-results.md)**
