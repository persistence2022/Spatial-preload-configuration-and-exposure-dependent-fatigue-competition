# High-amplitude block

The counted record runs from the first positive peak through the negative peak to the next positive peak. It includes all 173 stored states from 46 to 218. Descending and ascending segments are also counted individually. Rainflow counting retains residual half cycles. Stresses are tensile positive in MPa. Bending moments use N mm. Angles use degrees.

Run the following command from Data and Code.

    python -B Block/block.py --output ../../Reproduction/Block

The calculation checks twenty full-block damage maxima against the load-domain solution, including the governing locations and angles. Each layout contributes three resistance curves for two bolt populations and four weld definitions. Damage is dimensionless. The competition index is the natural logarithm of the larger bolt maximum divided by the weld maximum. The relative margin is the difference of the two largest group maxima divided by their sum.

The opening table reports area in square millimetres on the flange surface. It lists the share with available gap values and the share with computed gaps above 0.0001 mm at contact pressures no greater than 0.001 MPa, each relative to total area. The two azimuths designate paired numerical layouts of the same joint.
