[Home](../README.md)  |  [Guide: Understand](../guide/1-understand.md)

# Math

Everything we calculated, ready to run.

## Size a mount for your own antenna (no code)

Open [BOSE-mount-sizing-calculator.csv](BOSE-mount-sizing-calculator.csv) in Excel or Google Sheets and change the inputs in column B. The results update.

## Rerun our numbers

You need Python 3.10 or newer.

```
cd math
pip install -r requirements.txt
python run_all.py
```

It takes about a minute. It recomputes every result, redraws the figures and tables into `math/ieee/`, rebuilds the calculations PDF in `math/`, and compares the results with ours in [expected_numbers.json](expected_numbers.json). The last line should say that they match. GitHub runs the same check on every change.

## What each file does

| File | What it does |
|---|---|
| [run_all.py](run_all.py) | runs everything and checks the results |
| [bose_mount_math.py](bose_mount_math.py) | the main results, figures and tables (steps 2 to 7 and 18) |
| [bose_mount_simulations.py](bose_mount_simulations.py) | the rubber-bush finite-element model (step 6) and the 180,000 simulated pointings (step 18) |
| [bose_mount_calculations.py](bose_mount_calculations.py) | writes the [calculations PDF](../reports/BOSE-mount-calculations.pdf) |
| [bose_mount_drawings.py](bose_mount_drawings.py) | redraws the 14 fabrication sheets into `math/`: run `python bose_mount_drawings.py` |
| [ieee_style.py](ieee_style.py) | the plot and table style |
| [bom.txt](bom.txt), [fea_results.txt](fea_results.txt) | masses from the Fusion model and the stress-study results (JSON) |

The guide uses the weighed 7.5 kg horn, so the whole telescope is 40.9 kg. `whole_mass_kg` in `bom.txt` is lower because the CAD horn weighs 5.6 kg.
