# Spatial preload, damage activity and resistance assignments

Run from `Data and Code` with Python 3.11 or later and the standard library. Choose a new output directory. The calculation uses the saved four-ramp responses and requires no finite element solve.

```text
python -B Spatial_Mechanisms/spatial_mechanisms.py --output ../../Reproduction/Spatial_Mechanisms
```

## Change of activity at fixed material points

A positive-count EC3 cycle contributes damage when its effective stress range reaches or exceeds the cutoff. A point is active if any of its cycles contributes. The two contrasts use the same uniform preload ratio of 0.60. The spatial layouts have low-preload sector centres at 45° and 225°. All changes below refer to the 225° layout relative to the 45° layout.

The cycle histories in `Research_Assets/14_循环激活机制/raw_sources` contain effective range and cutoff in MPa at zero-based positions 6 and 7 of `values`. The script identifies all changes from the uniform baseline among the archived EC3 histories. The layout and local point number link each such change to `selected_material_point_activation.csv`. The cross-layout key consists of the bolt, instance, element, integration point and material angle. A point belongs to the direct spatial contrast exactly when its activity changes in one of the two comparisons with the uniform baseline. The change direction reverses for a point present only in the 45° contrast. The 511 points in both comparisons have identical uniform cycle records and equal changes, so the two spatial layouts agree there. The full-population counts in `Fig_spatial_preload_zero_and_positive_damage_source_spatial.json` provide a separate count by population and direction.

The prescribed and equilibrated forces in `Research_Assets/11_空间预紧实测分析/spatial_retained_matched_points.csv` identify each bolt. The main-bolt azimuth table gives the spatial commands independently. The words lower, higher and unchanged refer to prescribed preload. Retained force refers to the saved axial force at the end of installation.

* `bolt_activity.csv` gives the gain and loss of positive EC3 damage by bolt. Each changed point enters once.
* `activity_by_command.csv` groups the 96 bolts by population and command change. It reports the number of bolts with changes, the affected point counts and the largest absolute difference in retained force in newtons.
* `unchanged_share.csv` gives the fraction of changing points on bolts with unchanged commands. The denominator counts material points with changed EC3 activity. The fraction depends on the material-point discretisation and the cutoff.

## Peak locations

`peak_locations.csv` links the saved maxima in `000_to_180_primary.json` to bolt forces and checks site identities against the spatial population file used for the activity totals. Both files are in `Research_Assets/05_继承图表与源数据`. The 45° and 225° layouts correspond to the first and second records of each paired result. For bolts, direction is the section fibre angle. For welds, it is the angle relative to the in-plane normal. Main-bolt azimuth locates the bolt on the flange. All angles are in degrees. Empty fields have no corresponding variable for the reported population. The maximum over all bolts uses the common curve specified for that row. A ratio of population maxima can compare different material points.

## Resistance assignments

`resistance_assignments.csv` combines the main and side bolt envelopes from `Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv` for the same layout and weld definition. The twelve common-curve cases use EC3, F1 or W3 for both populations. The eight additional cases assign W3 to main bolts and F1 to side bolts or reverse those assignments. These sensitivity scenarios retain the mechanical response, weld assessment and diameter corrections for the 48 mm main bolts and the assumed 27 mm side bolts. The resistance assignment varies independently of the structural model. Each assignment uses both DNV and IIW extrapolation with sector search and fixed-normal assessment.

Population damages are dimensionless. The controlling population has the largest damage. The larger bolt population damage divided by weld damage defines relative bolt demand. Gains compare the 225° value with the 45° value. The joint gain compares maximum damages across all three populations. Only `joint_change_percent` uses percent units.

For positive values x and y the first possible tie under independent relative bounds has radius |x − y| / (x + y). The bolt–weld radius compares the larger bolt damage with weld damage. The population radius compares the two largest of the three damages. The smaller radius over the two layouts controls the corresponding paired classification. The exact numerator and denominator refer to the minimum bolt–weld radius. For the ±10% bounds the six damage multipliers vary independently from 0.9 to 1.1. All 64 corners reselect the maxima. A stability flag of one requires both endpoint classifications to persist strictly throughout the box. These bounds describe sensitivity to relative errors.

The calculations use rational arithmetic for comparisons of the supplied decimal damages and 40 significant digits for decimal evaluation of derived ratios. Peak records from different serialisations are compared at relative tolerances of 10⁻¹³ for the population file and 10⁻¹⁴ for the resistance table. Classification uses the unrounded entries of the resistance table.
