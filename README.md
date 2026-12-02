# Spatial preload and fatigue competition

Computational sources and scientific data for **Spatial preload configuration and exposure-dependent fatigue competition in a bolted-welded lattice wind turbine tower joint**.

## Contents

| Path | Purpose |
|---|---|
| `Data and Code/Research_Assets` | MATLAB and Python analyses, full-precision scientific inputs, cycle records and native drawing sources |
| `Data and Code/baseline_tools` | Source integrity checks, isolated numerical launcher and numerical comparisons |
| `Data and Code/Numerical_Tables` | Fatigue parameters, companion tables and five self-contained finite-element input decks |
| `Data and Code/Baseline_Data` | Scientific records linked by `Data_Index.json` |
| `Data and Code/Validation_Domains` | Reproduction of the decision-specific comparisons in Supplementary Tables S6–S8 |
| `Figure_Register.json` | Correspondence between paper figures, scientific inputs and supported reconstruction programs |
| `Figure_Captions.json` | Captions for the 15 main and 38 supplementary figures |

Native FIG, SVG and PowerPoint files retain plotted arrays, vector geometry and editable compositions. Reference exports within `Research_Assets` are retained where the documented source checks or drawing workflows use them. Publication exports are generated in the output locations described in the run guide.

## Numerical reproduction

Use Windows, MATLAB R2024b and Python 3.10 or newer for the numerical checker. The numerical workflow was executed with MATLAB 24.2.0.2712019 and Python 3.12.14. Figure export uses Python 3.11 or newer with PyMuPDF 2.2. Native PowerPoint composition requires Microsoft PowerPoint. Software dependencies and third-party notices are included with their corresponding modules.

From the repository root, enter the numerical package and check the 263 scientific sources.

```powershell
cd "Data and Code"
python -B baseline_tools/verify_baseline.py --root Research_Assets --mode source --output ../../Reproduction/source_integrity.json
```

Run the analyses in a new directory outside the repository, supplying the local executable paths.

```powershell
python -B baseline_tools/reproduce_baseline.py --source-root Research_Assets --work-dir ../../Reproduction/numerical --matlab "C:/Path/To/MATLAB/R2024b/bin/matlab.exe" --figure-python "C:/Path/To/Python/python.exe"
```

The launcher measures physical memory, checks the input contract, creates an isolated copy, runs the MATLAB analyses and compares 58 deterministic CSV files and five cycle tables. It operates on supplied scientific records. The five finite-element input decks support separately planned Abaqus computations with a compatible licensed installation.

Reproduce the supplementary numerical comparison tables with

```powershell
python -B Validation_Domains/build_validation_tables.py --output ../../Reproduction/validation_tables --verification ../../Reproduction/validation_checks.json
```

`Data and Code/Run_Guide.md` specifies the analysis and figure entry points, units, random states and numerical tolerances. Figure reconstruction uses the supplied plot data and native vector sources. Original database extraction requires the corresponding Abaqus database, while the documented postprocessing uses the compact scientific records distributed here.

Use a short checkout directory on Windows and enable Git long-path support when needed with `git config core.longpaths true`. The repository retains exact file bytes through `.gitattributes`.

## Scientific quantities

Damage and normalized exposure are dimensionless. Force, stress, length and moment use N, MPa, mm and N mm unless a display conversion is stated. Nominal preload commands and retained equilibrated forces are distinct quantities. Material points and assessment conditions retain their association with the underlying structural simulations. Full-precision data are preserved separately from rounded figure labels.
