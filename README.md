# BOSE: an open-source mount for a hydrogen-line radio telescope

A welded steel alt-azimuth mount that lets **one person** point a 7.5 kg horn antenna anywhere in the sky and let go. It stands on five legs, needs no brake or gears, and comes apart into three pieces. Apart from the horn, ours cost under ₹5,000 (about US$55), mostly because we used scrap steel.

<p align="center">
<a href="guide/5-results.md"><img src="images/00-cover.jpg" alt="The finished mount with its horn, standing on five legs" width="64.7%"></a>
<a href="guide/4-point-it.md"><img src="images/turning-the-horn.gif" alt="One person turning the horn in elevation by one handle" width="32.3%"></a>
</p>

**Status:** the mount is built and works. The receiver comes next, so this horn hasn't observed the hydrogen line yet.
**Also on Instructables:** [Why Five Legs? Math That Keeps Our Radio Telescope Standing](https://www.instructables.com/Why-Five-Legs-Math-That-Keeps-Our-Radio-Telescope-/)

## Start here

| I want to… | Go to |
|---|---|
| **Build this mount** | [Get ready](guide/2-get-ready.md), then [Build](guide/3-build.md) |
| **Fit my own antenna** | [Four steps, below](#fit-your-own-antenna) |
| **Understand the math** | [Understand](guide/1-understand.md) |
| **Find one part, drawing or CAD file** | [Parts index](parts/README.md) |
| **Check our numbers** | [Run one command](math/README.md#rerun-our-numbers) |

## The workflow

Five short stages, one page each. Every page links to the next.

| Stage | What you do | You're done when |
|---|---|---|
| **[1. Understand](guide/1-understand.md)** | Read the result at the top of each step. Skip the rest if you only want to build. | you know why it has five legs and no brake |
| **[2. Get ready](guide/2-get-ready.md)** | Collect the steel and bought parts, and print the [drawings](drawings/BOSE-mount-fabrication-drawings.pdf). | everything in the [parts index](parts/README.md) is on your bench |
| **[3. Build](guide/3-build.md)** | Follow the build order below. Ours took about 12 hours of welding and 6 of machining. | the horn stays where you leave it |
| **[4. Point it](guide/4-point-it.md)** | Turn a sky position into altitude and azimuth, and set them by hand. | the horn is on target |
| **[5. Results](guide/5-results.md)** | See how ours turned out, with references and credits. | you've told us how yours went |

### Build order

Each part has to fit the one before it, so do the check before you move on.

| Order | Build | Drawings | Check before you move on |
|---|---|---|---|
| 1 | [Cut the five legs](guide/3-build.md#step-10) | D01 | neighbouring feet are 882 mm apart |
| 2 | [Weld the base](guide/3-build.md#step-11) | D02, D03, D04 | all five feet touch the floor and the turntable plate is level |
| 3 | [Build the fork, fit the turntable](guide/3-build.md#step-12) | D05 to D08 | one straight bar slides through both sleeves, and the fork turns 360° |
| 4 | [Make the azimuth locks](guide/3-build.md#step-13) | D05, D13 | the rubber tips clear the plate by 4 mm |
| 5 | [Turn the axles, fit the bushes and handles](guide/3-build.md#step-14) | D09, D10 | each axle passes the grip test |
| 6 | [Make the horn brackets](guide/3-build.md#step-15) | D11, D12 | the horn swings freely with both axles in line |
| 7 | [Clean and paint](guide/3-build.md#step-16) | – | primed the same day it was cleaned |
| 8 | [Assemble and balance](guide/3-build.md#step-17) | D00 | you tilt the horn, let go, and it stays |

**Safety:** this is welding, grinding and lathe work. Every build step starts with its own safety note. If you're new to welding, work with someone who isn't.

## Fit your own antenna

1. **Weigh it and measure its opening.** Put both into the [sizing calculator](math/BOSE-mount-sizing-calculator.csv) (opens in Excel or Google Sheets).
2. **Change the leg length** until you like the lean angle. Ours can lean 49.3° before it tips.
3. **Find its balance point** by hanging it from a rope with everything fitted, as in [step 7](guide/1-understand.md#step-7), and put the axle there. Our calculated answer was wrong, so don't skip this.
4. **Redraw the brackets** ([D11](drawings/README.md) and [D12](drawings/README.md)) to suit its sides. For new CAD, change the constants in the [Fusion script](cad/README.md#rebuild-the-model-at-your-own-size) and run it.

## Main results

| | Result | Where from |
|---|---|---|
| Five legs instead of four | tipping edge 14 % farther out | [step 3](guide/1-understand.md#step-3) |
| Lean before it tips | 49.3°, or a 227 N push at axle height | [step 4](guide/1-understand.md#step-4) |
| Highest stress in the frame | 7.75 MPa, against a 207 MPa yield stress | [step 5](guide/1-understand.md#step-5), Fusion study |
| Balance error the bushes should hold | 50 mm | [step 6](guide/1-understand.md#step-6) |
| Horn's balance point | between bolt holes 7 and 8 | [step 7](guide/1-understand.md#step-7), **measured**, box off |
| Pointing by hand | 95 % within 1.9°, losing 1.2 % of the signal | [step 18](guide/4-point-it.md#step-18), simulated |

Numbers are calculated for 750 mm legs unless marked measured or simulated. Our own legs are still at 850 mm, which makes ours steadier.

## What's in each folder

| Folder | What's in it |
|---|---|
| [guide](guide) | the five pages of the workflow |
| [parts](parts/README.md) | every part, with its STEP and STL, plus the bill of materials |
| [drawings](drawings/README.md) | 14 fabrication sheets, as one PDF and as pictures |
| [cad](cad/README.md) | the whole mount for Fusion and as STEP, and the scripts that build it |
| [math](math/README.md) | the sizing calculator and the code behind every number |
| [reports](reports/README.md) | the full report and the supporting calculations |

To get everything, press the green **Code** button and choose **Download ZIP**.

## Help, credits and licence

- **Stuck, or built one?** Open an [issue](https://github.com/notnamansinha/BOSE/issues). [CONTRIBUTING.md](CONTRIBUTING.md) says what helps us most.
- **Credits:** this was Phase III of the BOSE Antenna project at Ahmedabad University. The [full credits](guide/5-results.md#credits) name everyone.
- **Licence:** text, photos, drawings and CAD are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and code is MIT. You can build it, change it, share it and sell it, as long as you credit us and share your version of the design under the same licence. See [LICENSE](LICENSE).
