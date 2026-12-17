# Data and code

The package contains the numerical analyses, full-precision scientific records and editable sources for 16 main figures and 40 supplementary figures. `../Figure_Register.json` maps each publication number to its panels, numerical data, native source and programs. `../Figure_Captions.json` is the single caption collection.

## Layout

| Location | Contents |
|---|---|
| `Research_Assets` | MATLAB and Python analysis modules, local input tables, compressed cycle records and native figure sources |
| `baseline_tools` | Numerical source manifest, isolated execution launcher and result comparison program |
| `Numerical_Tables` | Complete companion tables, fatigue parameters and five finite-element input decks |
| `Baseline_Data` | Scientific source records associated with the data identifiers in `../Data_Index.json` |
| `../Figures/Main` | Generated publication exports for the 16 main figures |
| `../Figures/Supplementary` | Generated publication exports for the 40 supplementary figures |

Keep the directory names and their relative arrangement intact when extracting or moving the package. Native source filenames identify the computational assets. Publication numbers are provided by the register. The repository supplies the reconstruction sources within `Data and Code`. The root `Figures` directories and graphical-abstract exports are generated outputs. The `artwork_files` paths in `Figure_Register.json` specify these export destinations, while `source_files` identifies the supplied reconstruction assets.

## Software and numerical entry

The numerical workflow uses Windows, MATLAB R2024b, Python, PowerShell and PyMuPDF. The standard-library numerical checker and launcher target Python 3.10 or newer. The complete figure-export environment uses PyMuPDF 2.2 and requires Python 3.11 or newer. The delivered Python workflow was executed with Python 3.12.14. The launcher accepts a separate figure-export Python executable through --figure-python. It does not require the MATLAB Parallel Computing Toolbox. The tested MATLAB version is 24.2.0.2712019. Install and license the selected software locally, and preserve the Unicode filenames.

Run the following commands from `Data and Code`. Replace executable paths with the corresponding local installations. Source verification uses the 263 files listed in `baseline_tools/numerical_assets_manifest.json`.

```powershell
python -B baseline_tools/verify_baseline.py --root Research_Assets --mode source --output ../../Reproduction/Source_verification.json
```

Run the numerical workflow in a new output directory.

```powershell
python -B baseline_tools/reproduce_baseline.py --source-root Research_Assets --work-dir ../../Reproduction/run01 --matlab "C:/Path/To/MATLAB/R2024b/bin/matlab.exe" --figure-python "C:/Path/To/Python/python.exe"
```

The launcher checks input hashes, measures live physical memory, copies the numerical sources, runs MATLAB and performs independent Python comparisons. It requires physical memory occupancy at or below 85 percent, measured with `GlobalMemoryStatusEx`. Set the optional environment variable `WAIT_FOR_PHYSICAL_MEMORY` to 1 to let the MATLAB modules wait up to four hours per memory check. The Python checks stop if the threshold is exceeded. Use a new output directory for each run. `--prepare-only` performs the source and isolated-copy checks without running the analyses.

The workflow regenerates numerical tables and its quantitative module figures. It compares 58 deterministic output CSV files and five cycle tables. The result directory contains the MATLAB log, module outputs, `Reproduced_Cycles` and `baseline_verification.json`. No finite-element solution is submitted.

| Module | Computation |
|---|---|
| `02_分析代码与数据` | Fatigue competition, branch and resistance comparisons, interval perturbations, and quantitative figures |
| `03_来源与材料点包络` | Fixed-point envelope coefficients and independent full-population evaluation |
| `11_空间预紧实测分析` | Decoding and comparison of 192 retained axial-force words |
| `13_谱暴露与损伤集中` | Concentration and population overlap for 48 fixed-point assessment records across 1516 spectrum bins |
| `14_循环激活机制` | Selected material-point cycle pairing and activity transitions from local gzip records |

`run_project('all')` is the unified MATLAB entry. Other supported modes are `modules`, `smoke`, `formal` and `verify_sources`. The exact saved-decimal envelope constructor is `03_来源与材料点包络/run_exact_pointwise_envelopes.py`. Run it in an isolated source copy to regenerate its segment and summary tables.

The configuration is `02_分析代码与数据/config/analysis.json`. Deterministic analyses initialize the Twister generator with seed 20261130, while the main workflow uses no random sampling. The separate conditional-capacity programs declare their own integration and Monte Carlo settings. Input, code and configuration hashes identify reusable caches. The complete launcher forces numerical recomputation before comparing the outputs.

Damage and normalized exposure are dimensionless. Forces use N, stresses MPa, lengths mm and moments N mm. Plot labels state display-unit conversions. The nominal preload ratio describes the imposed main-bolt command. It is distinct from the retained equilibrated force. `Numerical_Tables/Fatigue_parameters.json` contains the fatigue-curve and section parameters.

Scalar reconstruction comparisons use `abs(x - y) <= 2e-12 * max(1, abs(x))`, where `x` is the independently reconstructed reference value. This combines an absolute tolerance floor with relative scaling. Spectrum total-damage and cell-allocation comparisons use a relative limit of `2e-12` with exact zero-pattern checks, while population-overlap and cumulative-share comparisons use an absolute limit of `2e-12`. Logarithmic interval checks use an absolute limit of `2e-14`. Source hashes, saved binary words, counts and exact-zero conditions use exact comparisons. These implementation tolerances are separate from physical discretization and sampling errors. CSV byte comparisons apply to the stated MATLAB release and deterministic serialization.

## Editable figures and re-export

Publication exports remain separate from the analysis output directory. The numerical launcher does not rebuild all illustrations and inherited source graphics. Use `Research_Assets/figure_source_index.json` and `../Figure_Register.json` to select the appropriate native exporter.

The native source types are MATLAB FIG, editable SVG and PowerPoint. MATLAB FIG files retain their plotted arrays and graphic objects. SVG files retain vector geometry and text or outlined text. Figures 1, 3, S23 and S34 include the actual PowerPoint compositions. Figure S23 combines a quantitative SVG layer with a free-body diagram made from native PowerPoint shapes and text. Its MATLAB FIG retains the corresponding numerical graphics.

Microsoft PowerPoint on Windows is required for the PowerPoint export steps. Requirements for the vector programs are listed in `Research_Assets/requirements-figures.txt`. Method-illustration programs are in `Research_Assets/04_方法与机制图`. Quantitative and composite reconstruction programs are in `Research_Assets/05_继承图表与源数据/03_code/visual_reconstruction`.

Run the following command from `Research_Assets` to check the 36 inherited result sources handled by that exporter against the single caption collection.

```powershell
python -B "05_继承图表与源数据/03_code/visual_reconstruction/finalize_reconstructed_assets.py" --check-only
```

After editing and exporting a selected source, finalize its physical canvas.

```powershell
python -B "05_继承图表与源数据/03_code/visual_reconstruction/finalize_reconstructed_assets.py" --ids "Figure S24"
```

The finalizer uses a width of 183 mm and the source-index height. It preserves EMF drawing records. The `--root`, `--index` and `--captions` arguments can supply explicit paths. A further 17 figures use numerical module or PowerPoint exporters. Figures 16, S39 and S40 use the Python programs in Evidence_charts and the tables in Load_domain and Local_checks.

For Figure S23, run the complete composition sequence after modifying its quantitative source or native free-body diagram.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "05_继承图表与源数据/03_code/visual_reconstruction/rebuild_S33_powerpoint.ps1" -Root (Get-Location).Path -Matlab matlab -Python python
```

This entry extracts the quantitative panels, constructs the native PowerPoint diagram, binds the exact SVG layer, opens the composition in PowerPoint and exports PDF and EMF. Use these PowerPoint exports for the final Figure S23. The finalizer reads the Figure S23 entry in the publication-root caption JSON. A later MATLAB change requires this full sequence again.

The PDF exports contain vector graphics. EMF exports retain editable drawing records and nested vector metafiles. Some EMF polygon fills use small pixel-pattern brushes. Those textures are distinct from whole-page bitmap rendering.

## Original model inputs and source-generation programs

`Numerical_Tables/Finite_element_inputs.zip` contains three uniform-preload and two spatial-preload input decks. The uniform cases contain four installation and 30 service steps. Each spatial case contains four installation and four service steps. The archive manifest supplies member sizes, hashes, step cards and keyword counts. The five decks contain their text model definitions without external include-file dependencies.

The supplied data support the numerical entry points and saved-record figure reconstructions described in this guide. Editable native graphics retain the plotted arrays and structural objects. Logical source identifiers preserve the identity of the original extractions. Repeating an original Abaqus database extraction requires the corresponding solver database and its extraction environment. The compact package does not contain the multi-terabyte solver archive. The numerical launcher evaluates the supplied saved records without opening an original ODB or submitting a new solution.

A new solution of the input decks requires a compatible licensed Abaqus installation and a separate resource assessment. The numerical launcher and vector finalizer operate on the supplied saved records.


## Embedded-font PDF export

After rebuilding MATLAB figure sources, export their final PDFs with the embedded Times New Roman family. This step preserves the registered figure canvas and the plotted numerical arrays. Mathematical symbol fonts remain available for Greek letters and operators.

```powershell
python "Data and Code/export_figure_pdfs.py" --root . --matlab matlab
```

Run the command from the publication root. Use `--figures "Figure 2"` to export one selected MATLAB figure. The entry reads the current native sources from `Figure_Register.json` and synchronizes their source PDFs with the corresponding files under `Figures`. It does not replace PowerPoint compositions or their exports. An optional `--receipt` path records the operation outside the publication files. This final step follows any MATLAB renderer that uses `print -dpdf`, because that older export route may substitute unembedded Base14 fonts.


## Decision-specific numerical comparisons

The `Validation_Domains` module reproduces the finite-block competition intervals, local increment-refinement criteria, population tie margins and exposure-family summaries used in Tables S6–S8. It uses the supplied full-precision input subset and Python standard-library arithmetic. Run `python Validation_Domains/build_validation_tables.py` from this directory. The module verifies its input hashes and writes its scientific tables to `Validation_Domains/results`. See its README for exact scope and numerical tolerances. The original MATLAB analysis and its source contracts remain available through the entry described above.

## Local software discovery

The MATLAB and figure-export Python executables are supplied to the numerical launcher. PowerPoint is discovered from the local Windows Program Files directory. If Office uses a different installation layout, set `MML2OMML_XSL` to its `MML2OMML.XSL` file when rebuilding native mathematical objects. Optional browser-based SVG utilities accept `CHROME_EXECUTABLE`. Windows font lookup uses `WINDIR` rather than a user-specific path.

The supported numerical source contract contains 263 files. Full-precision data and the expected numerical result tables are included in that contract. Independent output checks are generated in the selected reproduction directory.

## Publication artwork

Use the native sources under `Research_Assets` and the paths in `../Figure_Register.json`. Numerical runs generate scientific data and module plots. Use the supplied publication sources to preserve panel geometry, labels and legends when exporting.

For Figures 1, 3 and S34 and the graphical abstract, follow `Artwork_Layout/README.md`. Figure S23 combines an editable MATLAB figure with a native upper free body in PowerPoint. The quantitative vector layer resides beside the native slide in `Research_Assets/05_继承图表与源数据/07_reconstructed_results/FigS33`. Use PowerPoint to export the assembled slide.

For the 12 supplementary figures with the registered source type Editable SVG, run the following command from `Data and Code`. It copies each registered vector source into a presentation-sized canvas and exports PDF and EMF to a separate directory. The other MATLAB figures retain editable paths, axes, text and legends in the registered FIG files.

```powershell
python -B Artwork_Layout/export_svg.py --output-dir "$HOME/JointVectorPlots"
```


## Paired spatial comparisons

See [Analysis workflow](Analysis_Workflow.md) for the order of the calculations and the interpretation of the finite cycles. The twelve pairs in Fig. 8 are also the inputs for the cross-layout sensitivity analysis in Table S5. Use Python 3.11 or later. From this directory run

```text
python -B Spatial_Comparisons/compare_layouts.py --output ../../Reproduction/Spatial_Comparisons
```

The output directory must be new. Compare all four CSV files with [the numerical results](Spatial_Comparisons/Results). [The analysis description](Spatial_Comparisons/README.md) defines each field and the dependence assumptions. The paired bounds are deterministic. The capacity probabilities use a separate model.


## Uniform reference for the cycle comparison

The three uniform decks in Numerical_Tables/Finite_element_inputs.zip use 30 service steps. Figure 9 compares the spatial layouts with a separate uniform layout at a nominal preload ratio of 0.60 on exactly the same four service ramps. From the Data and Code directory, run

    python -B Spatial_Comparisons/uniform_reference.py --output kk_r060_monotone0125_full.inp

This command requires Python 3.11 or later and an unused output path. It replaces only the 24 main-bolt preload commands in each spatial input by 558600 N. Both reconstructions must agree byte for byte and match the original four-ramp input digest. The cycle comparison uses paired half cycles in Baseline_Data/Data022. Rebuilding the input requires no finite-element solve.

## Joint hotspot intervals

From Data and Code, run

    python -B Spatial_Comparisons/joint_hotspots.py --output ../../Reproduction/joint_hotspots.csv

The routine reads the 67 active segments in Numerical_Tables/Exact_active_segments.csv. It compares the upper envelope of the competing groups against all 76 intervals in Population_control_intervals.csv. Adjacent intervals that differ only in the identity of a noncontrolling point are combined. The 40 rows in Spatial_Comparisons/Results/joint_hotspots.csv describe 36 joint families. The exact fractions and tie flags delimit the positions at which both sites attain the maximum. Station numbers follow the source identifiers.

For the paired gain bounds run

    python -B Spatial_Comparisons/compare_layouts.py --output ../../Reproduction/Paired_layouts

Choose a new directory for each set of paired results. The two minimum percentage gains across all rows of layout_gain_bounds.csv correspond to arbitrary positive factors shared across layouts and independent factors within 10% of unity.

## Conditional probabilities

In MATLAB R2024b set the current directory to Data and Code. Run the following to integrate each diagonal entry of the joint controller matrix for Figure S24(b) with two different grid spacings.

    addpath('Artwork_Layout')
    [joint,fine,coarse] = DN63_joint_tail();

The row and column order is main bolts, side bolts and welds. The matrix uses probabilities, whereas the panel displays percentages.

## Controller transitions

The [paired probability calculation](Conditional_Capacity/README.md) gives the joint and marginal probabilities for 252 bending and 336 torsion cases in Figures S24 and S25. These two CSV tables use decimal notation for the full probability range. Use them for rare-event values, including entries below binary64 resolution. The MATLAB figure sources provide the displayed curves and matrix. From Data and Code, run

    python -B Conditional_Capacity/paired_capacity.py

The program writes the two output tables beside the inputs. Use a separate working copy if retaining an earlier output.

## Spatial response and fatigue competition

The bolt and weld histories use the same 173 states of the four ramps in each layout. The uniform-preload exposure maps are a separate analysis. Keep each material point fixed throughout cycle counting.

* [Bolt sections and contact](Bolt_Response/README.md) provides the area weights, axial and bending components, fixed fibres and stress recovery with and without bending for Table S9.
* [Weld stress histories](Weld_Response/README.md) provides the station histories, normal search, sampling comparisons and changes of critical location for Table S10.
* [Spatial comparisons](Spatial_Mechanisms/README.md) separates unchanged and modified preload commands, tracks the controlling bolt and assigns fatigue curves to the main and side bolts independently for Table S11.

In a working copy, run the following commands from this directory with Python 3.11 or later and NumPy. The first two commands write into the respective Results folders. Use a new output directory for the third command.

    python -B Bolt_Response/section_response.py
    python -B Weld_Response/weld_response.py
    python -B Spatial_Mechanisms/spatial_mechanisms.py --output ../../Reproduction/Spatial_Mechanisms

Keep the supplied input files and directory structure together. The section and station histories are responses from the contact model. The recalculation changes the stress recovery, sampling or fatigue assessment while retaining those responses.


## Spatial preload and the bending spectrum

The [load-domain analysis](Load_domain/README.md) follows both saved branches of each preload layout. The [local checks](Local_checks/README.md) separate mean and varying bending moments and recover the sampling geometry at the weld that governs the IIW sector comparison. The [block calculation](Block/README.md) follows the two saved branches in chronological order. All three use the same prescribed forces and fixed material points.

Run the comparison from this directory with 64-bit Python 3.12 and NumPy. Choose a new output directory outside the package.

    python -B run_spatial_assessment.py ../../Reproduction/Spatial

The entry point checks the original high-amplitude block against both populations of bolts and all four weld definitions and recomputes the local and load-domain tables. It checks every output row in the numerical tables for the same labels and order. Floating point comparisons use a relative tolerance of 2 parts per billion with no absolute tolerance. The individual scientific tests use their own criteria.

Add `--figures` to produce SVG, PDF and EMF from the recomputed tables. The vector exports require Windows, Times New Roman and ReportLab.
