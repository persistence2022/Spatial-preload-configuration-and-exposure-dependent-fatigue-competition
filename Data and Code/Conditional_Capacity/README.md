# Paired control probabilities for Figures S24 and S25

Run `python paired_capacity.py` from this directory with Python 3.10 or later. The program uses the standard library and writes `DN63_joint.csv` and `CH83_joint.csv` beside the inputs. No random numbers are used.

## Inputs and scope

Each row in `DN63_damage.csv` or `CH83_damage.csv` contains six dimensionless population maxima. M, S and W denote main bolts, side bolts and welds. Suffixes 1 and 2 identify the first and second responses in the specified comparison. Values preserve the binary64 inputs to the finite-cycle capacity calculations. Read the input columns as floating-point numbers. These comparisons apply to the specified cycles and preload states.

- DN63 compares two successive bending cycles at a main-bolt preload ratio of 0.30. Each cycle follows +3.6950 to −4.9577 to +3.6950 in the dimensionless load coordinate. The twelve rows combine EC3, F1 and W3 bolt curves with four weld definitions.
- CH83 compares two torsional cycles, each from −5535 to +9675 to −5535 kN m. Low and high refer to main-bolt preload ratios of 0.30 and 1.00. The four paired comparisons cover changes between cycles at each preload and changes from low to high preload within each cycle. Each uses the EC3 bolt curve and one of four weld definitions. Main-bolt damage is zero in both responses.
- DNV and IIW identify the weld extrapolation offsets. Sector and normal refer to an angular search and a fixed normal, respectively.

## Probability model

Each population has an independent mean-one lognormal capacity. The same population capacities apply to both responses. The common coefficient of variation runs from 0 to 0.50 in steps of 0.025. Each population competes through its damage divided by capacity. Zero dispersion gives the deterministic maximum in each response. All deterministic maxima in these inputs are unique.

For positive dispersion, let s be the square root of log(1 + cv²). Subtract a common reference log damage and divide each log damage by s in the first and second response to obtain scores A and B. The controller is the population with the largest score minus its standard normal variate Z.

For the same controller i in both responses, condition on Zᵢ = z. Each other population k contributes the normal survival probability at z + max(Aₖ − Aᵢ, Bₖ − Bᵢ). Multiply the two probabilities by the standard normal density and integrate over z. The integration window extends 16 standard deviations on either side of the minimum of the Gaussian quadratic cost, including the positive parts of the two survival arguments.

For a transition from i to j, integrate over x = Zⱼ − Zᵢ, a normal variate with variance 2. The admissible interval extends from Aⱼ − Aᵢ to Bⱼ − Bᵢ. A nonpositive width gives zero probability. For the remaining population k, the independent variate Zₖ − (Zᵢ + Zⱼ)/2 has variance 3/2 and must exceed max(Aₖ − Aᵢ − x/2, Bₖ − Bⱼ + x/2). The interval is split where the active bound changes.

For CH83 the inactive main-bolt population is omitted. Side bolts govern when the standard normal difference (Zₛ − Z𝓌)/√2 is below log(S/W)/(√2 s). The two thresholds define the common-control tails and the intervening switch interval.

The code uses log probabilities, stable Gaussian tails and piecewise Gauss–Legendre integration. It compares 36 and 64 nodes per interval. The two rules must agree on zero status and to relative tolerance 10⁻¹⁰ at every positive probability. The output uses the 36-node rule. The data contain 252 bending and 336 torsional evaluations.

## Output fields

Each p_ij is the joint probability of controller i in the first response and j in the second. The p1 and p2 fields give the marginal probabilities. The switch probability sums the six off-diagonal joint entries. All probabilities are fractions. Multiply by 100 to obtain percentages. Read nonzero entries as decimal scientific notation, for example with Python’s `decimal.Decimal`. Conversion to binary64 can underflow for small probabilities. Near-unity entries can round to unity at the output precision. Use the supplied switch column or the off-diagonal sum for small switch probabilities.

Figure S24(a) selects W3 in the DN63 results. Panel (b) uses the fixed DNV normal and cv = 0.025. Figure S25(a) selects the two low-to-high comparisons. Panel (b) selects the two cycle-to-cycle comparisons. Panel (c) uses the first low-to-high comparison with the fixed DNV normal and cv = 0.50. The small probabilities in these files are numerical model outputs for the specified independent capacities, shared across the two responses.

