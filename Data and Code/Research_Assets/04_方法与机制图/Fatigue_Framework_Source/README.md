# Figure 3 source

For the published composition, run the entry in `Data and Code/Artwork_Layout` with `--figure Figure03`. The steps below construct the underlying objects in a separate working copy. Apply the publication layout to that composition using the same entry with `--composition` and the path of the generated PowerPoint.


The editable PowerPoint contains native section diagrams, connectors, text boxes, Office equations and two native charts with embedded workbooks. The PDF and EMF are exported from this same PowerPoint. No raster illustration is used.

The four panels explain fixed material points, the order of exposure mixing and point selection, three-population selection and the distinction between relative competition and whole-joint severity. The two numerical examples have separate assessment conditions. Angles in panel (a) are local cross-section fibre directions, not bolt-layout azimuths.

The CSV files preserve full-precision scientific values. fixed_point_contribution_matrix.csv contains the exact rational coefficients and four weighted contributions. spatial_population_example.csv contains the selected EC3 and DNV-sector comparison. plot_values.json contains the exact intersection and derived quantities. Edit Data in PowerPoint opens the actual chart workbooks.

The manuscript uses a 171 mm width. The native canvas is 1500 by 1061 points. The diagram follows the shared blue, slate and teal population colours and amber comparison highlight. Ordinary text uses Times New Roman and equations use Cambria Math.


Run build_figure3.py, draw_figure3.ps1, finalize_figure3.py, export_figure3.ps1 in that order. Python requires lxml and openpyxl. PowerShell editing and export require Microsoft PowerPoint on Windows. All paths are resolved relative to this sources directory. Generated preparation data remain in sources, and composition files are written to its parent directory. The PowerShell scripts accept -OutputDirectory and -PowerPointPath overrides. The composition exporter opens the PowerPoint read-only and verifies that its bytes remain unchanged.

The packaged CSV files preserve the source precision. Retained native PowerPoint files supply editable structural, chart and mathematical objects. Rebuilding the visualization does not run a finite-element analysis.

extract_candidates.py optionally reconstructs the numerical examples from the delivered full pointwise archive. It discovers Project_Standard above the source directory or uses PAPER_DATA_ROOT, which must point to that directory. It checks the input hashes and evaluates all 34560 source material points using exact rational arithmetic, then writes the CSV data and plot_values.json beside the script. This additional extraction is unnecessary when using the supplied figure data.
