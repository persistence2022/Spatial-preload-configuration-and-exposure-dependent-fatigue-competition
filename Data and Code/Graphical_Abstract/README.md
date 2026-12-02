# Graphical abstract

The editable composition is `Graphical_Abstract.pptx` at the package root. It combines the tower and joint geometry, a comparison of spatial preload arrangements, and a separate normalized-exposure analysis. Geometry, arrows, text, equations and the XY chart remain native PowerPoint objects.

## Data and interpretation

`spatial_comparison.csv` retains the complete precision of `Baseline_Data/Data019/spatial_pairs.csv`. Its twelve records combine three bolt-resistance scenarios with four weld-demand definitions. These are matched assessment views of the two arrangements.

The chart uses `delta_C` on the horizontal axis and `Gnode` on the vertical axis. `delta_C` is the competition-index difference for the 225-degree arrangement minus the 45-degree arrangement. `Gnode` is the corresponding whole-joint damage ratio. Both are dimensionless. The dashed horizontal reference is one. Each marker denotes one assessment view. EC3 uses blue circles, F1 grey squares and W3 orange triangles.

The two sector diagrams identify low-preload sectors centred at 45 and 225 degrees. Both arrangements have six main-bolt commands of 279300 N and eighteen of 651700 N. The nominal mean is 558600 N. All twelve competition-index differences are positive and eight joint-damage ratios are below one.

The right-hand result concerns continuous mixing from source-count weights to equal-bin weights. Point damage is accumulated before selecting the maximum within a population. The population envelopes have nineteen changes of the controlling material point in sixteen of forty-eight families. The controlling population remains unchanged in the thirty-six joint-level families. The manuscript defines these families and their matched response branches. The exposure expression in `exposure_equation.xml` is the native mathematical object for this calculation.

## Reproduce the composition

Use Windows with Microsoft PowerPoint installed and activated, PowerShell 7, Python 3.10 or later, `python-pptx`, `lxml`, and Pillow. The analytical workflow remains available through the main MATLAB entry described in `../Run_Guide.md`.

Run from this directory, selecting a new output directory outside the article package.

```powershell
python rebuild_graphical_abstract.py --package-root "C:\ArticleMaterials" --output-dir "C:\GraphicalAbstractOutput"
```

The entry imports the native geometry and mathematical objects, builds the exact-data chart, invokes Microsoft PowerPoint to edit the layout and export the figure, preserves the full-precision workbook values, and reopens the result read-only for export. The input article files are unchanged. Reproduction working files are stored in the selected output directory.

The output canvas is 1440 by 576 points. The PDF retains vector geometry and text. The optional PNG is 6000 by 2400 pixels with 300 dpi metadata. A 500 by 200 pixel preview supports inspection at the publisher's online display size.

## Editing

Edit shapes, connectors and text directly in PowerPoint. Double-click a mathematical object to edit its equation. The chart retains its embedded numerical workbook. PowerPoint or Excel can shorten stored decimal words when saving the workbook. The supplied precision utility restores the exact coordinate words from the CSV while retaining chart objects and caches. Run the reproduction entry after a numerical change so the workbook and figure use the same data.
