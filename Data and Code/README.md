# Data and code

Spatial preload patterns can shift fatigue control from welds to bolts

Start with [the run guide](Run_Guide.md) and [the analysis workflow](Analysis_Workflow.md). The [paired spatial analysis](Spatial_Comparisons/README.md) defines the layout contrasts, the sensitivity intervals and the thresholds. The [figure register](../Figure_Register.json) and [captions](../Figure_Captions.json) identify the sources and interpretation of all 56 article figures.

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
