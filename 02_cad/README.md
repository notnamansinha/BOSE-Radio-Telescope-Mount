[Home](../README.md)

# 02 CAD

| File or folder | Use it to |
|---|---|
| [BOSE-mount-assembly.f3d](BOSE-mount-assembly.f3d) | open the whole mount in Autodesk Fusion |
| [BOSE-mount-assembly.step](BOSE-mount-assembly.step) | open it in any other CAD program |
| [parts_step](parts_step) | open one part |
| [parts_stl](parts_stl) | turn one part in your browser |
| [fusion_scripts/BoseMountParts](fusion_scripts/BoseMountParts) | rebuild all 23 parts in Fusion, at your own sizes |
| [fusion_scripts/BoseMountSimModel](fusion_scripts/BoseMountSimModel) | rebuild the stress-study model |

## Rebuild the model at your own size

1. Download the repository (green **Code** button, **Download ZIP**) and unzip it.
2. In Fusion, open **Utilities > Scripts and Add-Ins**, press **+** and pick the folder `02_cad/fusion_scripts/BoseMountParts`.
3. Edit the constants at the top of the script: leg length, tube size and fork width.
4. Press **Run**. The STEP and STL files go to `02_cad/fusion_scripts/parts`, and the assembly to `02_cad/fusion_scripts/out`.

## Repeat the stress study

Run `BoseMountSimModel` the same way. Then in **Simulation > Static Stress** set library material Steel, fix the five leg undersides, put 75 N down on each sleeve, turn gravity on and use automatic bonded contacts. We got a peak of 7.75 MPa and 0.205 mm.

## Where the CAD differs from the build

Follow the drawings for these:

- **P11 axle:** modelled without its turned bush seats or thread (drawing D09).
- **P12 tee:** a stand-in with a fourth opening. Buy an ordinary three-way tee.
- **P15 wedge plate:** a fit model. Cut the plate from drawing D12.
- **P09 sleeves:** modelled 3 mm into the cap plates. Rest them on the plates instead.
- **P05 bearing:** a stand-in. Buy to the [bearing list](../01_bill_of_materials/README.md#bearing).
