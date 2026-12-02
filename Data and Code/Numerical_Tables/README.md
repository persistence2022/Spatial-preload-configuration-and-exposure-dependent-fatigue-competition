# Complete numerical tables

`Table_Index.json` lists each file, purpose, row count, column names, SHA-256 value and corresponding analysis asset. The eleven CSV files retain the complete scientific values used for the reported comparisons.

The `case_index` column in `Complete_population_perturbations.csv` identifies the one-based data row in `../Code_and_data/Research_Assets/02_分析代码与数据/results/formal/cases.csv`, excluding the header. Keep that table order when resolving an index. Population-possibility columns can overlap because more than one population can be feasible under the same perturbation interval.

Fields ending in `_exact` and the integer numerator/denominator fields retain exact saved-decimal arithmetic. Read them as text or with Python `fractions.Fraction` rather than converting them through rounded spreadsheet display values. The JSON `fixed_point` and `winning_fixed_point` cells preserve their complete material-point keys. `source_archive_member` identifies a member of the supplied fixed-point archive.

Accumulated damage is dimensionless. Normalized envelope values represent damage per unit mapped exposure. `C` is the natural logarithm of the bolt-to-weld damage ratio. Lambda, relative perturbation and total-variation distances are dimensionless. The three ratios describe different mathematical quantities and should retain their column meanings. Rows share simulations, loading bins and material points.

`Fatigue_parameters.json` gives the piecewise fatigue-curve parameters and effective-section definitions with their units and cutoff rules. `Finite_element_inputs.zip` contains five complete text input decks. Its manifest records the archive member names, source bytes, SHA-256 values and step definitions. This archive can be inspected separately from the numerical workflow.

The portable commands and executed verification coverage are provided in `../Code_and_data/Run_Guide.md`.
