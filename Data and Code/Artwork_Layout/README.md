# PowerPoint figures

Use Windows with Microsoft PowerPoint, PowerShell 7, Python 3.10 or later, lxml, Times New Roman and Cambria Math. From this directory, choose a new output directory outside the article package.

```powershell
python -B publish.py --output-dir "$HOME/JointArtwork"
```

To export one composition, add `--figure Figure01`, `--figure Figure03`, `--figure FigureS34` or `--figure Graphical_Abstract`. The full set uses the following editable PowerPoint sources within `Data and Code`.

| Figure | Source |
|---|---|
| Figure01 | Research_Assets/04_方法与机制图/Figure01_Method.pptx |
| Figure03 | Research_Assets/04_方法与机制图/Mechanism02_Selection.pptx |
| FigureS34 | Research_Assets/04_方法与机制图/Figure03_MechanicalInterpretation.pptx |
| Graphical_Abstract | Graphical_Abstract/Artwork_Source/Graphical_Abstract.pptx |

The script copies each source to the new output folder. Microsoft PowerPoint applies the panel typography and source notes, saves the editable slide and exports its PDF and EMF. The script then removes personal file properties. No numerical analysis is run.

`layout.py` contains the drawing instructions for the four native compositions. To apply the layout to an independently generated composition with the supplied object order, add `--figure` and `--composition` together. The composition scripts for Figures 1 and 3 and the graphical abstract are documented in their source directories. Preserve native object names and order when using this option. Formatted slides are recognised by their connector names and retain their editable layout.

After changing numerical data, update the chart workbook and any linked callouts or shaded regions before export. Check the chart coordinates against the source CSV files. Native PowerPoint exports may differ in document properties or platform-specific font records.

## Supplemental vector panels

The SVG export entry uses Python with pypdf, Windows, PowerShell 7 and Microsoft PowerPoint. The SVG is the source of the visible content. The paired PDF and EMF provide the canvas size and device bounds so that re-exported panels occupy the same space in Word.

```powershell
python -B export_svg.py --output-dir "$HOME/JointVectorPlots"
```
