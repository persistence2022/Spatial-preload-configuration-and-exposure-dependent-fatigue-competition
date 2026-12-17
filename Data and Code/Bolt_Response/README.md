# Bolt response and flange opening

Run the following from the Data and Code directory with Python 3.10 or later. The program uses the standard library and regenerates all four CSV tables under Results.

    python -B Bolt_Response/section_response.py

## Quantities and inputs

The two layouts have low-preload sector centres at 45° and 225°. Both follow the same four load ramps. The analysis window between the first and second positive peaks contains 173 saved states at the original increments. State 0 denotes equilibrium before the service block. States 46, 132 and 218 are the first positive peak, negative peak and second positive peak.

The three compressed CSV inputs contain selected finite element outputs and their identifiers. They can be read directly with the gzip module.

| Input | Contents |
|---|---|
| States | State index, step, frame, increment, step time and dimensionless load coordinate for each layout |
| Sections | Local axial force SF1 in N and section moments SM1 and SM2 in N mm at the integration point of all 960 beam sections at each retained state |
| Contact | Reference coordinates and tributary area of all 5358 FLX nodes, contact pressure in MPa and opening in mm at states 0, 46, 132 and 218 |

Section properties and fatigue curves are read from [Fatigue parameters](../Numerical_Tables/Fatigue_parameters.json). Weld damage is taken from the corresponding spatial layouts in [Spatial resistance comparisons](../Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv). All damage calculations use the same finite load block.

## Calculation and outputs

**Contact_areas.csv.** Each FLX node is assigned by the azimuth of its undeformed position to a 15° bolt pitch, including its lower boundary and excluding its upper boundary. The row labelled all uses the entire surface. The opening criterion requires COPEN above 0.0001 mm and CPRESS at most 0.001 MPa. A blank gap has no defined COPEN measurement. The open fraction uses the full reference area of the region as denominator. The separate coverage fraction gives the share of area with a defined gap. Both columns report percentages.

**Fixed_fibres.csv.** For each layout the program evaluates the same three material fibres. For angle θ, stress area A and section modulus Z, the section stress in MPa is SF1/A + (SM1 sin θ − SM2 cos θ)/Z. The angle is local to the bolt cross section. The maximum and minimum total stress identify two states. Signed component differences use this same ordered pair and therefore add to the total stress range. The force change is in kN and moment changes are in N m. Rainflow damage uses the complete 173-state history of each fibre.

**Group_maxima.csv.** Each group maximum is reselected from every included section and direction after three-point rainflow counting with residual half cycles. The full calculation uses a 2.5° grid and 173 states. The finer angular grid halves this interval to 1.25°. The decimated history retains every fourth state from the start of each leg plus its endpoint, giving 45 states. The three-peak history retains only the two positive peaks and the negative peak between them. These tests vary sampling of the saved response. The axial-only calculation omits both bending terms in stress recovery while retaining the original section forces, with no change to the finite element solution. In this calculation the angle is left blank. When several sections tie, the first maximiser is listed.

**Joint_control.csv.** The full, finer-angle and axial-only results are each paired with the unchanged weld estimates for the given load block and layout. The governing group has the largest of the three damage maxima. Multiple groups with equal maxima are joined by a plus sign.

