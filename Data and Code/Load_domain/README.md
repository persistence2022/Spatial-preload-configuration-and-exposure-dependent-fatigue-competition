# Bending load domain of the two spatial layouts

The calculation compares 45° and 225° low-preload sector centres. It holds each saved structural response fixed while varying the bending excursion, the exposure assigned to each spectrum cell and the fatigue curves applied to the bolts. It uses the same curve for both bolt groups in each comparison. All four weld assessments use the D curve.

## Reproduction

Use Python 3.11 or later and NumPy. From the Data and Code directory, choose an output path that does not exist and run

    python -B Load_domain/load_domain.py --output ../../Reproduction/Load_domain

The program locates the inputs relative to its own directory. The optional `--data-root` argument selects another copy of Data and Code with the same structure. Inputs are read only. The calculation uses one Python process and sets numerical library thread counts to one. It requires no finite element software.

[histories.py](histories.py) reads the inputs and projects the stresses. [fatigue.py](fatigue.py) constructs the histories, counts cycles and selects the population maxima. [tables.py](tables.py) verifies the original block and constructs the paired comparisons, scan brackets and cell contributions. The reference outputs are in [Results](Results).

## Load histories and exposure

The main and side bolt sections and weld stations share the 173 saved states from 46 to 218. Matching uses the layout, state sequence, analysis step, frame, step time and dimensionless bending coordinate q. The table [verified_dimensionless_bin_axes.csv](../Baseline_Data/Data008/verified_dimensionless_bin_axes.csv) defines 1,516 distinct cells by source row and column. Each cell spans its mean q plus and minus one half of its range. The code verifies the coordinates as fractions and converts the endpoints to double precision for interpolation. Cell DN63 (row 63, column 118) contains both extreme coordinates, approximately −4.9576648841 and +3.6950386215.

| Route | History | Exposure |
|---|---|---|
| `original_block` | Saved record from +5 to −5 and back to +5, including both response branches | One block |
| `full_retrace` | +5 to −5 to +5 on one branch | One excursion |
| `upper_trim` | DN63 upper endpoint to −5 and back on one branch | One excursion |
| `support` | DN63 upper endpoint to DN63 lower endpoint and back on one branch | One excursion |
| `upper_scan` | Upper endpoint from 3.70 to 5.00 in steps of 0.01, with the lower endpoint fixed at the DN63 minimum | One excursion per scan point |
| `equal_bins` | Each cell on one branch | One excursion per cell, 1,516 in total |
| `source_counts` | Each cell on one branch | Each cell weighted by its source count, summing to 748,835,686.076833 |

The descending branch comprises states 46 to 132. The ascending branch comprises states 132 to 218. For each branch separately, the interpolation knots are ordered by increasing q. The path starts at the upper endpoint, passes through all interior knots in descending q, visits the lower endpoint once and retraces the same branch to the upper endpoint. Both calculations therefore use the same start and end convention even when they traverse saved states in reverse order. An endpoint inside a knot interval uses linear interpolation. No extrapolation is required. At q = 0 the interpolation continues through the straddling knot interval. The 178 cells spanning zero each form a single excursion.

Each branch retains the contact history of the original high-amplitude response. Retracing a branch does not solve for contact after a different reversal. The response at a given q can differ by branch. The pair of branch results measures that dependence without establishing upper or lower physical bounds. All 131 scan limits exceed the spectrum maximum on the positive side. The scan describes specified excursions within the saved response range. Exposures have no assigned service duration. Compare layouts within the same history and weighting rule.

## Fixed material points and cycle damage

The section forces come from [Bolt_Response](../Bolt_Response/README.md) and the stress tensors from [Weld_Response](../Weld_Response/README.md). The effective sections and S–N parameters come from [Fatigue_parameters.json](../Numerical_Tables/Fatigue_parameters.json).

* Bolt stress at a fixed local angle θ is SF1/A + (SM1 sin θ − SM2 cos θ)/Z. The 144 angles from −180° through 177.5° give 34,560 main-bolt fibres across 240 sections and 103,680 side-bolt fibres across 720 sections.
* Weld stress is σnn cos²θ + σtt sin²θ + 2τnt sin θ cos θ. Multiplication by max(1, t/25)^0.2, with thickness t in mm, gives the stress used for damage. The full DNV and IIW station sets contain 1,396 and 1,412 stations. A 2.5° grid from −60° through +60° gives 68,404 and 69,188 station–angle pairs. The fixed normal uses the 0° subset. The methods differ in station coverage as well as extrapolation.
* Each finite record is counted separately. After removing consecutive duplicate values and monotone interior points, three-point rainflow counting closes the older range when the next range is at least as large. A closure at the record start and each residual range receive half weight. Internal closures receive unit weight. Equal first and last stresses on a retraced excursion do not trigger periodic extension, rotation of the sequence or transfer of residuals between cells.
* For range r in MPa, the unit-cycle damage is r³/A₁ for r ≥ k and r⁵/A₂ below the knee k. EC3 additionally sets damage to zero strictly below its cutoff. Equality at the cutoff uses slope 5. The W3, F1 and D laws have no positive cutoff. All laws give zero damage at zero range. The three bolt laws represent resistance scenarios.
* Each cell's damage is multiplied by its exposure and summed **at one fixed location and direction**. The maximum over locations and directions is then taken separately for each population, layout, branch and exposure rule. A peak can move when the exposure weights change. Summing the maxima selected separately for each cell would mix different material points.

## Screening and numerical checks

Let V denote the sum of absolute stress increments on the one-way part of an excursion. Rainflow counting with residual half cycles gives Σ wᵢrᵢ = V on the retraced record. Removal of an internal cycle subtracts twice its range from total variation. A half cycle subtracts its range. The code checks this identity against half the record variation for every counted history. Each rᵢ is at most V.

For the two slopes define c₃ = max(1/A₁, k²/A₂) and c₅ = max(1/A₂, 1/(k²A₁)). Each cycle damage is bounded by both c₃r³ and c₅r⁵ even when the tabulated S–N branches differ slightly at the knee. Thus the excursion damage is at most min(c₃V³, c₅V⁵). The program computes V by multiplying the absolute stress increments by the respective traversed fractions of the knot intervals. It sets the EC3 bound to zero only when V is below the cutoff times (1 − 10⁻⁹). The exact damage calculation uses the unmodified cutoff. For the original two-branch record, the bound is c₃ times half its total variation times its squared stress range.

The sum of cell bounds with nonnegative weights bounds the corresponding sum of damages at the same point. The search evaluates points in order of decreasing bound and stops when every remaining bound is less than the best calculated damage times (1 − 10⁻⁹). Equal maxima return the first maximiser encountered. The implementation uses floating-point arithmetic without directed rounding. The comparison with excluded points concerns only the sampled histories and angles.

The program checks all 20 original-block population peaks and their identities against [bolt group maxima](../Bolt_Response/Results/Group_maxima.csv) and [weld maxima](../Weld_Response/Results/Weld_control_and_sampling.csv). It also checks all twelve [original layout comparisons](../Baseline_Data/Data019/spatial_pairs.csv). The acceptance limits are 10⁻¹⁰ in relative peak damage and 10⁻¹⁰ in absolute gain or logarithmic contrast. These numerical comparisons do not assess model uncertainty.

## Reading the results

* [population_peaks.csv](Results/population_peaks.csv) gives one row per population maximum. The weld maxima use D and are shared by all three bolt assessments. `peak_damage` is the total for the specified exposure. `damage_per_excursion` divides by that exposure. The two spectrum routes list the envelope of all cells in `q_min` and `q_max`. The point counts and the largest excluded bound describe the numerical screen for each maximum.
* [paired_controllers.csv](Results/paired_controllers.csv) uses `resistance` for the common bolt curve and `weld` for the full-domain weld definition. The bolt damage is the larger of the main and side maxima. Joint damage is the largest of all three maxima. Every gain uses 225° divided by 45°. C = ln(bolt damage / weld damage) and ΔC = C₂₂₅ − C₄₅. The group tie radius is (first − second)/(first + second) for the two largest group damages. The bolt–weld radius uses the absolute difference between bolt and weld damage divided by their sum. Each radius is a fractional perturbation allowing a tie under independent symmetric relative variations.
* [scan_brackets.csv](Results/scan_brackets.csv) lists all strict sign changes of the indicated peak ratio minus one between adjacent upper limits, starting from DN63. A crossing of two group maxima can occur while a third group still governs. The sampled comparisons locate changes of ordering. They do not establish a unique transition, a continuous crossing between samples or a design threshold.
* [cell_damage.csv](Results/cell_damage.csv) gives **unweighted** single-excursion damage in each cell. For example, `main_W3_source_counts` uses the main-bolt point that maximises source-weighted W3 damage over all cells in the same layout and branch. Multiply that column by `source_count` before summing. Sum `main_W3_equal_bins` directly for the equal-exposure maximum. These two columns can refer to different fibres. The other group columns follow the same rule.
* [main_fibres.csv](Results/main_fibres.csv) identifies the three fixed W3 comparison fibres by location and angle, linking them to the `fixed_` columns of the cell table. They track the original-block maximum at 225° and the main-bolt maxima for the two weighting rules at that layout. The signed stress increments follow increasing q on the indicated branch. The original-block damage is shared by the two rows for the same layout and fibre. The final columns give the fractions of damage at each such fibre contributed by the nested upper-endpoint sets defined below.
* [upper_cells.csv](Results/upper_cells.csv) sorts by descending q upper endpoint. At each requested rank it includes all cells tied at the limiting endpoint. The exposure and damage fractions use the full spectrum totals under the same rule and at the same governing point. The nested sets overlap. Their definition uses the upper endpoint alone, so a high rank need not imply a large range or high damage.

