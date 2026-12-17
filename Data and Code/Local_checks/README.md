# Local sensitivity of bolt and weld fatigue estimates

The two spatial layouts place the lower-preload sector at 45° and 225°. This analysis compares the same 173 saved states from the first positive peak through the negative peak to the second positive peak (+5, −5, +5). Both bolt populations use the W3 resistance scenario. Welds use curve D. Damage is dimensionless and refers to one finite block.

## Reproduction

Use Python 3.11 or later and NumPy. Run the commands from the Data and Code directory, choosing new or empty output directories.

```text
python -B Local_checks/local_checks.py --output ../../Reproduction/Local_checks/Results
python -B Local_checks/mesh_check.py --output ../../Reproduction/Local_checks/Mesh
```

[local_checks.py](local_checks.py) generates the eight tables in [Results](Results). [mesh_check.py](mesh_check.py) generates the four tables in [Mesh](Mesh). Both programs locate the data relative to their own directory. The optional `--data-root` argument selects another Data and Code directory. The second program always reads its local [Inputs](Inputs) and the supplied [bolt peaks](Results/bolt_peaks.csv) and [weld peaks](Results/weld_peaks.csv) for comparison. Changing the first program's output directory leaves these references intact. Neither program runs a finite element analysis.

## Stress histories and fatigue calculation

The programs use the following sources.

- [Bolt section forces and moments](../Bolt_Response/Inputs) contain one integration point per beam element. The bolt mapping files under [Research_Assets](../Research_Assets) identify each instance and its ten element labels.
- [Weld tensors and stations](../Weld_Response/Data) give extrapolated in-plane stresses, thicknesses, coordinates and local directions. Bolt and weld records match by layout, state sequence, step, frame, time and dimensionless load coordinate for states 46–218.
- [Fatigue parameters](../Numerical_Tables/Fatigue_parameters.json) specify the effective sections, thickness correction, intercepts and knees.
- [Finite element inputs](../Numerical_Tables/Finite_element_inputs.zip) provide the two spatial models for checking beam connectivity, end constraints and the local brace mesh.
- [DB3 sample locations](Inputs/db3_locations.csv) identify the toe node, fraction of wall thickness, containing face, interpolation weights, position and local directions from the original surface registration. [DB3 surface stresses](Inputs/db3_surface.csv) contain the six global components in MPa at each available surface point before extrapolation. The 5,190 records cover both layouts, all 173 states and 15 available offsets across stations 1–4 of DB3 B+. These are selected records from the saved finite element output.

At each fixed material point and direction, three-point rainflow counting retains residual half cycles. The calculation removes repeated values and monotone interior points. For histories with at most one reversal, the endpoint and reversal ranges give the half cycles directly. For effective range r, the damage per cycle is r³/A₁ at and above the knee and r⁵/A₂ below it. Each population maximum follows accumulation at fixed points.

The mode with bending retained and the axial-only mode are checked against the [W3 reference peaks](../Bolt_Response/Results/Group_maxima.csv). The weld calculation checks the full-domain maximum, its location and direction, and the best other station against the [D reference peaks](../Weld_Response/Results/Weld_control_and_sampling.csv). The relative tolerance for damage is 10⁻¹⁰.

## Bolt bending and end conditions

Each of the 24 main bolts and 72 side bolts has ten consecutive B31 elements. The calculation uses 144 fixed local fibre directions from −180° to 177.5° in 2.5° steps. The signed stress in MPa is

```text
σ(θ) = SF1 / As + λ (SM1 sin θ − SM2 cos θ) / Zs.
```

The bending factor λ applies to both populations. The values are 0, 0.50, 0.60, 0.65, 0.70, 0.80, 0.90, 0.95, 0.98, 1, 1.02, 1.05 and 1.10. At zero, the angle is blank because all directions coincide. The first maximiser is listed for ties. Each population is searched again after a change in stress recovery or section selection.

| Case in [bolt_peaks.csv](Results/bolt_peaks.csv) | Stress recovery and search domain |
|---|---|
| all | All ten sections at the stated λ. |
| ordinal_j | Only section j of every bolt, with all directions eligible. |
| trim_k | Omit the first and last k sections of every bolt, with k from 1 to 4. |
| predicted_ends | Replace the first and last section records with predictions from the inner eight sections. Search all ten sections. |
| mean_only | Retain the axial force and the instantaneous mean of each moment component over the ten sections of the bolt. |
| variation_only | Retain the axial force and each moment component's departure from its instantaneous ten-section mean. |

[bolt_ends.csv](Mesh/bolt_ends.csv) lists the 192 beam-end multipoint constraints of type BEAM. The two spatial models share the same end connections. Main bolt 04 spans 192 mm, with 50 solid nodes coupled at each end. Side bolt 59 spans 60 mm, with 24 solid nodes at each end. The program checks that the ten elements are consecutive and of equal length to within 0.001 mm.

For [end_prediction.csv](Results/end_prediction.csv), the program fits a constant axial force and a straight line for each moment component against section ordinal j = 2,…,9, separately for each bolt and state. It extrapolates to j = 1 and 10. These are the first and last integration points along the bolt. The maximum absolute discrepancy across a continuous circle of fibre directions is |ΔSF1|/As + √(ΔSM1² + ΔSM2²)/Zs. The table reports the maximum over all bolt–state pairs at each end of each population.

[bolt_profiles.csv](Results/bolt_profiles.csv) gives the signed stress contributions at −142.5° for main bolt 04, 0° for main bolt 16 and 57.5° for side bolt 59. At each section the highest and lowest total stresses define one ordered pair for both contributions. Separate columns give the angle, range and damage after angular reselection.

Under the original W3 assignment, all ten single-position searches and all four symmetric exclusions retain the change from weld to main-bolt control for all four primary weld assessments. Omitting the two outermost sections of every bolt lowers the 225° main peak by approximately 0.11% and the 45° side peak by approximately 46%. The largest fibre discrepancy in the interior fits is below 0.000004 MPa. Retaining the section-average moment preserves all four changes. Retaining only deviations from that mean gives no main-bolt control. At λ = 1.02 the 45° layout shifts to side-bolt control under the DNV normal. At 1.05 and 1.10 both fixed normals select side bolts at 45°. Both sector searches retain the original group change at these settings.

The interior fits check spatial consistency within the beam solution. End restraints can influence the moment field throughout the bolt, including the interior sections. Quantifying their physical effect requires a different mechanical model or local measurements.

## Weld domains and direction searches

At each station the fixed direction φ runs from the toe normal towards the tangent. The projected stress is

```text
σ(φ) = σnn cos²φ + σtt sin²φ + 2τnt sinφ cosφ.
```

The program searches −60° to 60° inclusive at spacings of 2.5° and 0.625°. Zero spacing denotes the fixed normal. With t in mm, the factor max(1, t/25)^0.2 multiplies each range for damage evaluation. All stress ranges in the tables precede this correction. The factor is one at DB3 B+ (9 mm) and (28/25)^0.2 at TC1-18 (28 mm).

[weld_peaks.csv](Results/weld_peaks.csv) reports the maximum and the best other station in each search. The full domains contain 1,396 DNV stations and 1,412 IIW stations. Common stations match exactly on detail, local station number, instance, thickness, coordinates and both local unit vectors. The 1,396 matches cover the entire DNV domain. The [16 additional IIW stations](Results/iiw_only.csv) each have local number 1. The 1,411-station test `omit_station_1` removes only station 1 of DB3 B+ (site 1866) from the IIW domain.

[db3_profile.csv](Results/db3_profile.csv) compares stations by straight-line distance from site 1866. The same-angle columns hold the local angle at the best direction of site 1866 for that layout and search. Other columns reselect the angle at each station. [db3_scaling.csv](Results/db3_scaling.csv) multiplies all three extrapolated tensor components at site 1866 by one factor and repeats the direction and station searches. Other stations and bolt estimates remain fixed.

For the 2.5° sector, the IIW weld peak decreases by 2.30% over the full domain and by 17.01% on the common domain. Omitting site 1866 alone recovers the common-domain maximum at both layouts and both angular resolutions. At 225°, the next station on that detail lies 8.89 mm away and reaches about 71% of the site 1866 damage.

## Local mesh and extrapolation at DB3 B+

[db3_faces.csv](Mesh/db3_faces.csv) traces sampling on the pipe exterior of instance XG0913-1-RAD-2. Both spatial inputs have identical brace coordinates and connectivity. The program applies the instance rotation and uses single-precision reference coordinates to match the original surface registration. Nodes 364 and 365 define the pipe axis. Nodes 364, 395, 356 and 388 define the fitted circular cross section. The outer and inner radii are approximately 162.5 and 153.5 mm.

The program identifies exterior faces from element adjacency. The two surface coordinates are the axial position and polygonal circumferential distance from the toe. At each prescribed offset, the program inverts the bilinear four-node face map, checks the registered nodes, shape weights and projected location, and follows opposite faces through the thickness. The reported condition number uses the two-norm of the face mapping Jacobian and its inverse. The axial margin is the station coordinate minus the first available axial coordinate at the prescribed circumferential offset. Its sign gives the position relative to the start of the surface along the pipe axis.

| Station 1 sample | Distance from toe | Containing face | Axial margin | Largest nodal weight |
|---|---:|---|---:|---:|
| IIW 0.4t | 3.6 mm | 16765/S4 | 5.3381 mm | 0.5960 |
| DNV 0.5t | 4.5 mm | 13074/S6 | 4.4537 mm | 0.4260 |
| IIW 1.0t | 9.0 mm | 13074/S6 | 0.0328 mm | 0.9703 |
| DNV 1.5t | 13.5 mm | Outside | −4.3508 mm | — |

Both IIW faces have two C3D8R elements through the wall. The face edge lengths divided by thickness span 0.565–0.988 at the near point and 0.850–0.982 at the far point. The corresponding Jacobian condition numbers are 2.886 and 2.413. The far IIW point assigns 97.0348% of its interpolation weight to node 370, which belongs to two bricks. The missing far DNV point excludes station 1 from the DNV search.

The archived global stress samples were formed from the arithmetic mean of the adjoining single-integration-point brick stresses at each node, followed by face interpolation. The supplied stresses start at this interpolated stage. For each offset the program projects its global tensor into its own local circumferential and axial basis. It combines the corresponding local components by

```text
IIW = (5/3) σ(0.4t) − (2/3) σ(1.0t)
DNV = (3/2) σ(0.5t) − (1/2) σ(1.5t).
```

[db3_recovery.csv](Mesh/db3_recovery.csv) compares all three recovered in-plane components with the supplied weld histories at four IIW and three DNV stations over both layouts. The 7,266 component comparisons use an absolute tolerance of 10⁻⁷ MPa. The maximum discrepancy is below 2 × 10⁻¹³ MPa. The near and far differences refer to the same high and low states selected by the resulting stress. For weighted contributions A and B, the relative condition number of that difference is (|A| + |B|)/|A + B|. At 225° and local angle 45°, the contributions at states 218 and 132 are 461.4252 and −171.6386 MPa. Their sum is 289.7866 MPa and the relative condition number is 2.1846.

Three further columns quantify absolute stress sensitivity at a fixed direction. The sample gain sums the absolute extrapolation coefficients. For the nodal gain, each weight multiplies the corresponding extrapolation coefficient and the outer product of the global projection direction with itself. Contributions to the same node are combined before summing the Frobenius norms of the coefficient matrices. The brick gain first distributes each nodal coefficient equally among its incident bricks and combines contributions to each brick. Each gain bounds the scalar stress error for unit absolute input errors at the corresponding level, using the Frobenius norm for tensor errors.

[db3_offset_test.csv](Mesh/db3_offset_test.csv) changes the two histories before extrapolation at station 1 only. The near multiplier is 1 + δ. The far multiplier is either 1 + δ or 1 − δ. The scan runs from −5% to +5% in 0.1 percentage point increments. Every test repeats rainflow counting and angular selection and compares the highest IIW damage with the unperturbed bolt peaks.

At 225° on the 2.5° grid, increasing the near history by 4.7% and decreasing the far history by 4.7% gives 2.23653 × 10⁻⁵, below the W3 main-bolt peak of 2.24560 × 10⁻⁵. At 4.8% the weld reaches 2.24985 × 10⁻⁵ and governs. The finer sector grid gives the same bracket. Increasing both histories by 5% retains main-bolt control. The bracket refers to adjacent sampled perturbations. These tests provide no estimate of the physical error distribution. Both models use the same mesh, so the comparison cannot establish mesh convergence.

## Paired comparisons

[paired_control.csv](Results/paired_control.csv) joins each bolt case with each weld domain and direction search. Subscripts 45 and 225 denote the low-preload sector centre in degrees. The largest population maximum determines control. Main gain is the 225° main peak divided by the 45° main peak. Weld change is the corresponding weld ratio minus one, in percent. C is the natural logarithm of the larger bolt maximum divided by the weld maximum. ΔC subtracts the 45° value from the 225° value. The tie radius is the difference between the two largest values divided by their sum, as a fraction. It compares populations in the paired table and distinct stations in the weld table.

