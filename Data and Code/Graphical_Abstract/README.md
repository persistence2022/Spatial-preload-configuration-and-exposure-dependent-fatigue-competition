# Graphical abstract

The single-slide source in `Artwork_Source/Graphical_Abstract.pptx` contains two editable charts, the native tower and joint drawings, and two Office equations. The canvas measures 1440 by 900 points.

The central plot compares matched equilibrated states with the six lower-preload bolts centred at 45° and 225°. The commanded forces are 279.3 kN for six bolts and 651.7 kN for eighteen bolts. Both layouts have a nominal mean of 558.6 kN. The horizontal coordinate is `delta_C`, the competition index at 225° minus the value at 45°. The vertical coordinate is `100 * (Gnode - 1)` in percent. The dashed horizontal reference marks zero change in joint damage. Twelve pairs combine three bolt resistance choices and four weld stress definitions. The bolt-to-weld damage ratio increases in all 12 pairs. Control shifts from welds to main bolts in the four W3 assessments. Peak joint damage falls in the other eight assessments.

The right plot shows damage per unit normalised exposure for main bolts on the descending branch with W3 resistance and a nominal preload ratio of 0.30. The source-count mixture fraction runs from 0.9999 to 1 in the displayed window. The blue envelope accumulates damage at fixed material points before selecting the maximum. Interpolating between independently selected endpoint maxima gives a peak overestimate of 49.7400%.

Use Windows with Microsoft PowerPoint, PowerShell 7, Python 3.10 or later and lxml. Run the following command here with a new output folder outside the article package.

```powershell
python -B rebuild_graphical_abstract.py --output-dir "$HOME/GraphicalAbstractOutput"
```

The script opens a copy of the editable source in Microsoft PowerPoint and saves PPTX, PDF and EMF. See `Artwork_Source/README.md` for the data and composition procedures. The reconstruction entry for the four native PowerPoint figures is in `../Artwork_Layout`.

The comparison of the two spatial layouts uses the high-amplitude block. The spectrum result covers 48 nominal pairs across both response branches and both weighting rules. The uniform-preload envelope is a separate population comparison. See Load_domain/Results/paired_controllers.csv for the paired assessments.
