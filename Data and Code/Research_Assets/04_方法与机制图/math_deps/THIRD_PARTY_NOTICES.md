# Third-party mathematical conversion components

The `latex2mathml` Python module, version 3.81.1, is used to convert mathematical expressions to MathML. It is developed by Ronie Martinez and contributors and is distributed under the MIT License. The complete upstream licence is provided in `LICENSE.latex2mathml.txt`.

- Project and versioned source: https://github.com/roniemartinez/latex2mathml/tree/3.81.1
- Versioned licence: https://github.com/roniemartinez/latex2mathml/blob/3.81.1/LICENSE

The included `latex2mathml/unimathsymbols.txt` retains its own copyright and licence notice. The mapping is copyright 2011 Günter Milde and is distributed under the LaTeX Project Public License, version 1.3 or later. Its original header and contents are preserved. The licence is available at https://www.latex-project.org/lppl.txt.

The converter is imported as a Python module. Command-line launchers are not required by the figure programs. The module metadata identifies the third-party package. The upstream `dist-info/RECORD` is installation metadata and is not an inventory of this research package. The project file manifest identifies the files delivered here.

Native Office mathematics additionally uses `MML2OMML.XSL` from a local Microsoft Office installation. The figure program currently reads `C:/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL`. Configure that path for another Office installation. This Microsoft stylesheet, MATLAB, PowerPoint and the Python runtime are not redistributed here. The other required Python packages are listed in `Research_Assets/requirements-figures.txt`.

These notices apply to the named third-party components. They do not assign a software licence to the research code or a licence to the research data.
