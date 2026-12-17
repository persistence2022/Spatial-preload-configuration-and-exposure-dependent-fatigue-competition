# Weld response under spatial preload

Run from the Data and Code folder with Python and NumPy.

    python -B Weld_Response/weld_response.py

The program writes five CSV tables to Weld_Response/Results. Use --output followed by a separate directory to keep the supplied results intact. If the folder is moved, --data-root selects the directory that contains Research_Assets.

## Data

The two compressed CSV files in Data contain the in-plane components of the extrapolated weld stress tensor for each low-preload sector position. The entries retain the original local stress values in MPa at all 173 saved states of the assessed bending cycle. The spatial layouts share a prescribed mean main-bolt preload of 558.6 kN and the same four load ramps. The fatigue window starts at the first positive extreme, reaches the negative extreme and ends at the second positive extreme.

Join the tensor records to Stations.csv by site_id and to States.csv by layout and sequence. Station numbers are local to a weld detail and extrapolation method. The DNV and IIW constructions use 1396 and 1412 stations, respectively. Station coordinates and thickness are in mm. The unit vectors n and t denote the in-plane normal and tangent to the weld toe. The positive angle runs from n towards t. States.csv provides the order, analysis step, frame, step time and dimensionless load coordinate q in each layout.

The W3 main and side bolt maxima are taken from Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv for the matching layout. The bolt values remain fixed during changes to the weld calculation. The W3 thread condition is a resistance scenario.

## Calculation

The normal stress at a fixed material angle is the sum of the two normal components weighted by the squared direction cosines and twice the shear component times their product. The reported stress range is the maximum minus the minimum of this history before the thickness correction. Three-point rainflow counting retains residual half cycles. Monotone histories and histories with one reversal use their exact half-cycle ranges directly. Each cycle range is multiplied by the greater of unity and the thickness in mm divided by 25, raised to the power 0.2. The D curve in air has a knee at 52.63 MPa. The slopes are 3 and 5 with decimal logarithms of the intercepts of 12.164 and 15.606 above and below the knee, respectively. Equality uses slope 3.

The fixed-normal direction uses zero degrees. The sector spans both endpoints from −60° to 60°. The primary grid uses a 2.5° increment. Two denser grids use 1.25° and 0.625°. The sampling test selects 21 saved states at the nearest integer indices to 20 equal index intervals from 0 to 172, or the three load extrema at indices 0, 86 and 172. These selections sample the same finite element solution. They probe time-history resolution, leaving solver increments and mesh unchanged.

## Tables

- Weld_critical_points.csv compares both layouts at the union of their governing weld station and direction pairs on the primary grids.
- Weld_selected_histories.csv gives the signed normal stress in MPa at these fixed locations throughout the fatigue window.
- Weld_control_and_sampling.csv gives the largest weld damage, its location and range, the largest damage at any other station, and the governing group. Zero angular spacing denotes the fixed normal. C is the natural logarithm of the greater bolt damage divided by the maximum weld damage. The tie radius is the absolute difference between those two damages divided by their sum.
- Weld_station_maxima.csv gives the governing angle at each station on the 2.5° and 0.625° grids.
- Sampling_effects.csv compares each reduced sample with all 173 states at each fixed direction, and each denser angular grid with the primary direction search at each station. A significant entry has reference damage of at least 0.001 times the reference group maximum. The damage criteria are 5% of reference damage at significant entries and 0.001 times the group maximum elsewhere. The range criterion at fixed directions is the greater of 0.1 MPa and 1% of the reference range. Fields for range deviations are blank when the comparison reselects the angle. The normal is included in each sector, so its separate results are excluded from the sector totals.

At a spacing of 2.5°, the two layouts and two extrapolation methods give 275,184 station and direction comparisons. All 21-state ranges meet the range criterion. With three extrema, 816 ranges exceed it. Both reduced samples preserve all eight maximum weld damages and their locations. Refining the direction search from 2.5° to 0.625° increases the four sector maxima by 0.0359% to 0.0809% and preserves the critical stations.

