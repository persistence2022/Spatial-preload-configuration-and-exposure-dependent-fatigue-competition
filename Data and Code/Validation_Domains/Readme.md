# Validation-domain tables

Run the accompanying standard-library Python program from this directory.

```text
python -B build_validation_tables.py --output results
```

Python 3.10 or later is required. No numerical package, Abaqus installation or MATLAB session is required by this auxiliary entry point. The program checks the nine input identities, reconstructs six finite-block competition-index intervals, recalculates 2778 range and 2778 damage-criterion ratios from IEEE 754 words using exact fractions, recomputes 126 tie radii and checks the recorded 48 point-envelope and 36 joint-envelope families.

The two presentation tables are `results/validation_domains.csv` and `results/component_model_applicability.csv`. `results/new_scientific_tables.json` contains the same table content and numerical summaries. The other CSV files retain the computed values and point-level exact fractions. All input and output paths are relative to the program location or the supplied output directory.

The six logarithmic intervals use 60-digit Decimal evaluation of the serialized source maxima. The exact-fraction calculations preserve the original binary64 values. The program checks the consistency of the supplied scientific records and does not solve a new finite-element model. The component-validation table reports the scope and parameters of Du et al., Structures 81 (2025) 110224, DOI 10.1016/j.istruc.2025.110224, pp. 4–6. The original article is identified by its DOI and file hash and is not redistributed with this module.

The numerical comparisons have different populations and loading domains. The tables identify each domain explicitly. Observed finite-block bounds, local increment-refinement criteria and prescribed perturbation radii retain their separate meanings.
