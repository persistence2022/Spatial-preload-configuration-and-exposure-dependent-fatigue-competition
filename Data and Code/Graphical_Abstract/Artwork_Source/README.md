# Graphical abstract sources

For the published composition, run the entry in `Data and Code/Artwork_Layout` with `--figure Graphical_Abstract`. The steps below construct the underlying objects in a separate working copy. Apply the publication layout to that composition using the same entry with `--composition` and the path of the generated PowerPoint.


The PowerPoint contains native editable structural shapes, connectors, text boxes, two native charts with embedded data workbooks, and two Office math objects. The PDF is exported from this same PowerPoint in Microsoft PowerPoint.

`spatial_comparison.csv` contains the twelve matched finite-block assessment pairs. The scatter uses `delta_C` horizontally and `100 * (Gnode - 1)` vertically. EC3, F1 and W3 are the three resistance choices. Four weld definitions are represented within each choice.

`preload_positions.csv` retains the original bolt positions and nominal versus retained force fields. The ring diagrams show main-bolt positions with orientations 45 and 225 degrees and use colours based on `command_N`.

`exposure_plot.csv` supplies the plotted endpoint detail. Values are damage per normalised exposure multiplied by 10^12. The two selected material-point branches come from `exposure_segments.csv` for main bolts, nominal preload ratio 0.30, descending branch and W3 resistance. `exposure_summary.csv` supplies the whole-interval overestimate result. `population_controls.csv` retains the related component-control results.

To modify the drawing, open the final PPTX in Microsoft PowerPoint. Ungroup the structural and ring diagrams to edit their individual elements. Use Edit Data on either chart to inspect and revise its embedded workbook. CSV files retain the full source precision. If chart ranges or dimensions change, adjust the editable shaded regions with the chart or rebuild them from the plotted values. Select equations to edit them as Office mathematics.

No new finite-element analysis is needed to reproduce this visualization. The source records and comparison conditions appear in the slide notes. Canvas size is 20 by 12.5 inches, with native chart workbooks.


Run prepare_ga.py, draw_ga.ps1, finalize_ga.py, export_ga.ps1 in that order. Python requires lxml and openpyxl. PowerShell editing and export require Microsoft PowerPoint on Windows. All paths are resolved relative to this sources directory. Generated preparation data remain in sources, and composition files are written to its parent directory. The PowerShell scripts accept -OutputDirectory and -PowerPointPath overrides. The composition exporter opens the PowerPoint read-only and verifies that its bytes remain unchanged.

The packaged CSV files preserve the source precision. Retained native PowerPoint files supply editable structural, chart and mathematical objects. Rebuilding the visualization does not run a finite-element analysis.
