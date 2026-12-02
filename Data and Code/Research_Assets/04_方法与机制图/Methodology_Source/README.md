# Methodology figure source

The final PowerPoint is the editable publication source. It contains native structural shapes, bolt-layout elements, text boxes, connectors and six Office equations. No slide-sized image is used. Slide notes identify the manuscript sections, illustrative elements and retained original geometry.

Open the final PPTX in Microsoft PowerPoint to edit the drawing. Logical bolt-layout groups and retained structural groups can be ungrouped for component edits. Equations remain native Office mathematics. The canvas is 1600 by 1230 points. At the 171 mm manuscript width, ordinary labels of 26 points scale to approximately 7.9 points.

The source file original_method.pptx supplies the retained structural objects. preload_positions.csv preserves the registered bolt azimuths and nominal force commands used for the two layout diagrams. spectrum_weights.csv and exposure_plot.csv retain related numerical records. The finite path and contact and material-point icons are explanatory method schematics.

Run build_methodology.py, draw_methodology.ps1, finalize_methodology.py, export_final_figures.ps1 in that order. Python requires lxml. PowerShell editing and export require Microsoft PowerPoint on Windows. All paths are resolved relative to this sources directory. Generated preparation data remain in sources, and final figure files are written to its parent directory. The PowerShell scripts accept -OutputDirectory and -PowerPointPath overrides. Final export opens the PowerPoint read-only and verifies that its bytes remain unchanged.

The packaged CSV files preserve the source precision. Retained native PowerPoint files supply editable structural, chart and mathematical objects. Rebuilding the visualization does not run a finite-element analysis.
