# Spatial preload contrasts

Run from `Data and Code` using Python 3.11 or later and its standard library. Choose an output directory that does not yet exist.

```text
python -B Spatial_Comparisons/compare_layouts.py --output ../../Reproduction/Spatial_Comparisons
```

The calculation reads the 36 population records in `Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv` and uses the two nonuniform layouts for each resistance and weld definition. The twelve pairs combine EC3, F1 and W3 bolt curves with DNV and IIW extrapolation and sector search or fixed normal. They share a structural model. The program checks the nominal contrasts against `Baseline_Data/Data019/spatial_pairs.csv` to an absolute tolerance of 1e−13 for numerical agreement between implementations.

All gains use the 225° layout divided by the 45° layout. At each layout the larger of main and side bolt damage defines bolt damage. The maximum over those two populations and welds defines joint damage. The competition index C is the natural logarithm of bolt damage divided by weld damage. A positive contrast means that C increases. Bolt control at a given layout requires a positive value of C at that layout.

Population damages receive positive multipliers in [1 − ε, 1 + ε]. The independent case permits a different multiplier for every population and layout. The linked case uses one multiplier per population across both layouts. Each comparison reselects the maxima. A sign is retained only if it is strict throughout the specified interval. These deterministic bounds specify admissible variation. Counts refer to alternative assessment definitions.

## Companion tables

* `layout_thresholds.csv` reports nominal contrasts, the smallest relative bounds admitting a tie in each comparison, and the bounds on the C contrast for arbitrary positive linked multipliers. The value `none` indicates that no admissible relative bound below unity permits a tie. The endpoint tie is the first bolt versus weld tie at either layout.
* `layout_threshold_ranges.csv` summarizes the minimum and maximum over the paired definitions for each resistance and for all comparisons. Relative bounds are fractions.
* `layout_intervals.csv` gives exact extrema before display rounding for the contrast and joint gain at each prescribed bound. Binary flags identify retained directions and classifications. The weld to bolt flag requires weld control at 45° and bolt control at 225° throughout the bound.
* `layout_counts.csv` aggregates these flags. Both signs refer to the direction of the change in C and the direction of the change in joint damage. Both labels refer to the two endpoint classifications. The last column requires all four statements to hold.

The calculations use rational comparisons on the supplied decimals. Logarithms and square roots use 54 decimal digits of working precision. The tables print up to 17 significant digits. No random sampling is needed.
