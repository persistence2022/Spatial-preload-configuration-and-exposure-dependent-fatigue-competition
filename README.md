# Spatial preload patterns can shift fatigue control from welds to bolts

The analysis files, data and illustrated methods are organised by scientific task.

## Contents

| Path | Purpose |
|---|---|
| `Data and Code/Research_Assets` | MATLAB and Python analyses, full-precision scientific inputs, cycle records and native drawing sources |
| `Data and Code/baseline_tools` | Source integrity checks, isolated numerical launcher and numerical comparisons |
| `Data and Code/Numerical_Tables` | Fatigue parameters, companion tables and five self-contained finite-element input decks |
| `Data and Code/Baseline_Data` | Scientific records linked by `Data_Index.json` |
| `Data and Code/Validation_Domains` | Reproduction of the decision-specific comparisons in Supplementary Tables S6–S8 |
| `Figure_Register.json` | Correspondence between paper figures, scientific inputs and supported reconstruction programs |
| `Figure_Captions.json` | Captions for the 16 main and 40 supplementary figures |

The four-ramp uniform reference for Figure 9 can be reconstructed from either spatial deck using the [matched comparison procedure](Data%20and%20Code/Spatial_Comparisons/README.md).

Native FIG, SVG and PowerPoint files retain plotted arrays, vector geometry and editable compositions. Reference exports within `Research_Assets` are retained where the documented source checks or drawing workflows use them.

## Analysis

See [Data and Code](Data%20and%20Code/README.md) for all software requirements and instructions. The paired comparisons and finite loading histories are in the Spatial_Comparisons and Finite_load_paths directories.

## Local response

[Section forces, contact opening, weld histories and independent thread assignments](Data%20and%20Code/Run_Guide.md#spatial-response-and-fatigue-competition) reproduce the spatial comparisons in Tables S9 to S11.

## Spatial preload and loading frequency

Run the paired numerical assessment and generate the scientific figures with the [run guide](Data%20and%20Code/Run_Guide.md). The two layouts use identical sets of prescribed bolt forces. The [high-amplitude block](Data%20and%20Code/Block/README.md) follows the recorded loading sequence. The [spectrum analysis](Data%20and%20Code/Load_domain/README.md) retraces each stored branch separately.
