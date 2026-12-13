# Spatial preload contrasts

Run from `Data and Code` using Python 3.11 or later and its standard library. Choose an output directory that does not yet exist.

```text
python -B Spatial_Comparisons/compare_layouts.py --output ../../Reproduction/Spatial_Comparisons
```

The calculation reads the 36 population records in `Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv` and uses the two nonuniform layouts for each resistance and weld definition. The twelve pairs combine EC3, F1 and W3 bolt curves with DNV and IIW extrapolation and sector search or fixed normal. They share a structural model. The program checks the nominal contrasts against `Baseline_Data/Data019/spatial_pairs.csv` to an absolute tolerance of 1e−13 for numerical agreement between implementations.

All gains use the 225° layout divided by the 45° layout. At each layout the larger of main and side bolt damage defines bolt damage. The maximum over those two populations and welds defines joint damage. The competition index C is the natural logarithm of bolt damage divided by weld damage. A positive contrast means that C increases. Bolt control at a given layout requires a positive value of C at that layout.

Population damages receive positive multipliers in [1 − ε, 1 + ε]. The independent case permits a different multiplier for every population and layout. The linked case uses one multiplier per population across both layouts. Each comparison reselects the maxima. A sign is retained only if it is strict throughout the specified interval. These deterministic bounds specify admissible variation. Counts refer to alternative assessment definitions.

## Bounds on relative bolt demand

The damage ratio is the larger bolt damage divided by weld damage. The ratio gain is that ratio at 225° divided by its value at 45°. The gain in a comparison with arbitrary positive multipliers shared between layouts is bounded below by the smaller of the two bolt gains divided by the weld gain. If each of six multipliers varies independently between 0.9 and 1.1, the lowest gain is the nominal gain times (9/11)². These bounds use different admissible sets.

## Companion tables

* layout_gain_bounds.csv gives the nominal ratio gain and the lower bounds on its percentage increase. Use the smallest entry in each percentage column across the twelve paired assessments.

* `layout_thresholds.csv` reports nominal contrasts, the smallest relative bounds admitting a tie in each comparison, and the bounds on the C contrast for arbitrary positive linked multipliers. The value `none` indicates that no admissible relative bound below unity permits a tie. The endpoint tie is the first bolt versus weld tie at either layout.
* `layout_threshold_ranges.csv` summarizes the minimum and maximum over the paired definitions for each resistance and for all comparisons. Relative bounds are fractions.
* `layout_intervals.csv` gives exact extrema before display rounding for the contrast and joint gain at each prescribed bound. Binary flags identify retained directions and classifications. The weld to bolt flag requires weld control at 45° and bolt control at 225° throughout the bound.
* `layout_counts.csv` aggregates these flags. Both signs refer to the direction of the change in C and the direction of the change in joint damage. Both labels refer to the two endpoint classifications. The last column requires all four statements to hold.

The calculations use rational comparisons on the supplied decimals. Logarithms and square roots use 54 decimal digits of working precision. The tables print up to 17 significant digits. No random sampling is needed.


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
