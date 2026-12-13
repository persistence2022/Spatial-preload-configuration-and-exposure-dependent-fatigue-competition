# Reconstructing the fatigue comparisons

Keep this file beside `Run_Guide.md` and use the commands there for the full numerical workflow. The five input decks in `Numerical_Tables/Finite_element_inputs.zip` define the three uniform and two spatial preload cases. They contain the geometry, boundary conditions, contact, assembly loads, service history and output requests. The numerical workflow starts from recorded structural responses.

## Numerical sequence

1. Verify the 263 numerical inputs listed in `baseline_tools/numerical_assets_manifest.json` by SHA256 and file size. Create an isolated working copy. A reusable result requires matching input, code and configuration hashes.
2. Run the module checks and reduced case before the full analysis. The input checks include 15 invalid cases.
3. Reconstruct the 63 loading and resistance rows and 36 spatial rows. Apply the two weld projection definitions to the corresponding loading rows when evaluating the 126 competition indices.
4. Compare the population maxima at active rational breakpoints and in neighbouring intervals. Inspect 105 full-population checks. Reconstruct 192 retained bolt forces from their original single-precision values.
5. Allocate contributions over 1516 occupied bins for each of 48 fixed-point kernels, yielding 72768 entries, and evaluate 36 joint-level families.
6. Pair residual half cycles by material point and endpoints. The 23270 matched records represent 11635 point comparisons against a shared uniform baseline. The records have weight 0.5 and must retain multiplicity. Use the supplied cycle contract to check compressed and uncompressed inputs.
7. Compare the 58 deterministic tables by hash and five cycle tables by cell content and row multiplicity. Check the source hashes again. Execute the spatial sensitivity analysis using the accompanying instructions for Table S5.

## Numerical conventions

For a scalar reference value x and reconstruction y, the absolute tolerance is 2 × 10⁻¹² max(1, |x|). The logarithmic interval corner check uses an absolute tolerance of 2 × 10⁻¹⁴. Concentration metrics use their own relative tests. Integer counts, breakpoint relations, original numerical words and source identities require exact agreement.

The main numerical pipeline is deterministic. Its configuration uses Twister seed 20261130 with random sampling disabled. The paired-controller check in Supplementary Method S1 uses MATLAB Twister seed 1402604 for 200000 normal triples shared between two test pairs. The separate threshold check uses NumPy’s default generator with seed 20261130 for 600000 triples at twelve combinations of exposure and dependence. The conditional capacity calculations use the formulas and quadrature settings in Supplementary Method S1.

## Finite loading histories

The 21-state reference block runs from +5 to −5 and back to +5. The two repeated bending cycles use cell DN63 of the bending spectrum at a main-bolt preload ratio of 0.30. Each cycle runs from −124,375 to 166,875 kN m and back over 153 states. The two torsion cycles use cell CH83 of the torsion spectrum at preload ratios of 0.30 and 1.00. Each runs from −5535 to 9675 kN m and back over 257 states. Consecutive cycles share their boundary state within each loading history. Each cycle is assessed once.

The two tables in `Finite_load_paths` give the cell mean, range, signed moment per unit load coordinate and the ordered state coordinates for each separate cycle. State indices are zero based. A repeated boundary state belongs to both cycles. Use the moment per unit coordinate for the corresponding axis. The two axes represent separate histories.

Use the fatigue relationships in Numerical_Tables/Fatigue_parameters.json. The weld station populations and the DNV directional search are specified in Baseline_Data/Data026 and Baseline_Data/Data032. Geometry and sampling labels in the individual configuration records describe their associated cases.


## Uniform reference for the cycle comparison

The three uniform decks in Numerical_Tables/Finite_element_inputs.zip use 30 service steps. Figure 9 compares the spatial layouts with a separate uniform layout at a nominal preload ratio of 0.60 on exactly the same four service ramps. From the Data and Code directory, run

    python -B Spatial_Comparisons/uniform_reference.py --output kk_r060_monotone0125_full.inp

This command requires Python 3.11 or later and an unused output path. It replaces only the 24 main-bolt preload commands in each spatial input by 558600 N. Both reconstructions must agree byte for byte and match the original four-ramp input digest. The cycle comparison uses paired half cycles in Baseline_Data/Data022. Rebuilding the input requires no finite-element solve.
