[Home](../README.md)  |  [Parts index](../parts/README.md)

# CAD

| File | Use it to |
|---|---|
| [BOSE-mount-assembly.f3d](BOSE-mount-assembly.f3d) | open the whole mount in Autodesk Fusion |
| [BOSE-mount-assembly.step](BOSE-mount-assembly.step) | open it in any other CAD program |
| [fusion_scripts/BoseMountParts](fusion_scripts/BoseMountParts) | rebuild all 23 parts in Fusion, at your own sizes |
| [fusion_scripts/BoseMountSimModel](fusion_scripts/BoseMountSimModel) | rebuild the stress-study model (base, turntable and fork) |

Single parts are in the [parts index](../parts/README.md).

## Rebuild the model at your own size

1. Download the repository (green **Code** button, **Download ZIP**) and unzip it.
2. In Fusion, open **Utilities > Scripts and Add-Ins**, press **+** and pick the folder `cad/fusion_scripts/BoseMountParts`.
3. To change the design, edit the constants at the top of the script: leg length, tube size and fork width.
4. Press **Run**. It writes the STEP and STL files to `cad/fusion_scripts/parts` and the assembly to `cad/fusion_scripts/out`.

## Repeat the stress study

1. Run `BoseMountSimModel` the same way.
2. Open **Simulation > Static Stress** and set: library material Steel, the five leg undersides fixed, 75 N down on each sleeve, gravity on, automatic bonded contacts.
3. Solve. We got a peak of 7.75 MPa and 0.205 mm ([step 5](../guide/1-understand.md#step-5)).

## Where the CAD differs from the build

Follow the drawings for these:

- **P11 axle:** modelled without its turned bush seats or thread (drawing D09).
- **P12 tee:** a stand-in with a fourth opening. Buy an ordinary three-way tee.
- **P15 wedge plate:** a fit model. Cut the plate from drawing D12.
- **P09 sleeves:** modelled 3 mm into the cap plates. Rest them on the plates instead.
- **P05 bearing:** a stand-in. Buy to the [bearing list](../parts/README.md#bearing).
