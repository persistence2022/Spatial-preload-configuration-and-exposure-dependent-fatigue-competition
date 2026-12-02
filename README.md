# Fatigue competition in a bolted–welded wind-turbine connection

This repository contains the scientific data, numerical analyses, finite-element input decks and editable figures accompanying the study of spatial preload and exposure-dependent fatigue competition.

## Contents

- `Data and Code/Research_Assets` contains the MATLAB and Python analyses, full-precision source records and native graphics.
- `Data and Code/Numerical_Tables` contains the parameter tables and five self-contained finite-element input decks.
- `Data and Code/Validation_Domains` reproduces the decision-specific numerical comparisons used in Supplementary Tables S6–S8.
- `Figures` contains 15 main and 38 supplementary figures as vector PDFs and their actual editable sources.
- `Graphical_Abstract.pptx` and `Graphical_Abstract.pdf` contain the editable graphical abstract and its vector export.
- `Figure_Register.json`, `Figure_Captions.json` and `Data_Index.json` connect publication numbers, scientific records, source graphics and programs.

The tracked byte sequences are preserved by `.gitattributes`, including CSV line endings. On Windows, use a short checkout directory and enable Git long-path support with `git config core.longpaths true` when needed.

## Numerical reproduction

Use Windows, MATLAB R2024b and Python 3.10 or later for the numerical checker. Figure export uses a Python 3.11 or later environment with PyMuPDF 2.2. The numerical workflow was exercised with MATLAB 24.2.0.2712019 and Python 3.12.14. Microsoft PowerPoint is required for native PowerPoint composition and export.

From the repository root, enter `Data and Code` and verify the scientific sources.

```powershell
cd "Data and Code"
python -B baseline_tools/verify_baseline.py --root Research_Assets --mode source --output ../../Reproduction/source_integrity.json
```

Run the numerical analysis in a new directory outside the repository. Supply the executable paths for the local installations.

```powershell
python -B baseline_tools/reproduce_baseline.py --source-root Research_Assets --work-dir ../../Reproduction/numerical --matlab "C:/Path/To/MATLAB/R2024b/bin/matlab.exe" --figure-python "C:/Path/To/Python/python.exe"
```

The launcher measures physical memory, checks the input contract, creates an isolated copy, runs the MATLAB analyses and compares numerical outputs. It reproduces saved-record analyses without submitting a new finite-element solution. The five model input decks can be used for separately planned finite-element computations with a compatible licensed Abaqus installation.

For the supplementary validation tables, run the following command from `Data and Code`.

```powershell
python -B Validation_Domains/build_validation_tables.py --output ../../Reproduction/validation_tables --verification ../../Reproduction/validation_checks.json
```

[Run_Guide.md](Data%20and%20Code/Run_Guide.md) describes all entry points, units, deterministic settings, tolerances and editable-figure workflows.

## Data interpretation

Saved finite-element values, derived quantities and conditional assessment scenarios remain separate. Damage is dimensionless. Force, stress, length and moment use N, MPa, mm and N mm unless a figure states a display conversion. The nominal preload command and the retained equilibrated force are different quantities. Repeated assessment views and material-point records are associated with shared structural simulations.

Logical source identifiers retain record identity without requiring the original computer paths. Entries in `frozen_pointwise_inputs_manifest.json` resolve to members of the supplied ZIP. Other `source_records` identifiers describe the origin of supplied extracts and are not filesystem paths. The repository includes the saved records needed by the documented postprocessing, while the multi-terabyte solver databases are outside this distribution.

Third-party notices and licenses are retained with their corresponding libraries. Scientific job identifiers, format identifiers and actual software versions are part of the reproducibility information.
