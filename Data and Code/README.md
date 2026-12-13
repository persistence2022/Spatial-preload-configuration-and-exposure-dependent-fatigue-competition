# Data and code

Moving a low-preload sector can shift fatigue control from welds to bolts in a lattice wind turbine tower joint

Start with [the run guide](Run_Guide.md) and [the analysis workflow](Analysis_Workflow.md). The [paired spatial analysis](Spatial_Comparisons/README.md) defines the layout contrasts, the sensitivity intervals and the thresholds. The [figure register](../Figure_Register.json) and [captions](../Figure_Captions.json) identify the sources and interpretation of all 53 article figures.

## Controller transitions

The [paired probability calculation](Conditional_Capacity/README.md) gives the joint and marginal probabilities for 252 bending and 336 torsion cases in Figures S24 and S25. These two CSV tables use decimal notation for the full probability range. Use them for rare-event values, including entries below binary64 resolution. The MATLAB figure sources provide the displayed curves and matrix. From Data and Code, run

    python -B Conditional_Capacity/paired_capacity.py

The program writes the two output tables beside the inputs. Use a separate working copy if retaining an earlier output.
