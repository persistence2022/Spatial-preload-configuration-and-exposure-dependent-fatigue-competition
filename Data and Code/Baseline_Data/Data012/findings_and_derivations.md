# Evidence-supported results and analytic relations

## Common quantities

Let \(D_{\mathrm m}\), \(D_{\mathrm s}\) and \(D_{\mathrm w}\) denote the saved dimensionless group-maximum cumulative fatigue damage for main bolts, side bolts and welds under one specified exposure and resistance definition. Define \(D_{\mathrm b}=\max(D_{\mathrm m},D_{\mathrm s})\), \(D_{\mathrm n}=\max(D_{\mathrm b},D_{\mathrm w})\) and \(C=\ln(D_{\mathrm b}/D_{\mathrm w})\). These are scalars. Descriptive subscripts are upright. The sign of \(C\) classifies the saved criterion rather than an observed failure event.

## An exact decomposition separates main-bolt group amplification from the governing envelope

For matched main-bolt preload states 1.00 and 0.30, let \(G_j=D_{j,0.30}/D_{j,1.00}\) and \(G_{\mathrm b}=D_{\mathrm b,0.30}/D_{\mathrm b,1.00}\). Then

\[
\Delta C=\ln G_{\mathrm m}-\ln G_{\mathrm w}+\ln(G_{\mathrm b}/G_{\mathrm m}).
\]

The final term is the algebraic effect of taking the envelope over two bolt populations. It is not a separately measured shielding force or proof of a change in the active population. The 21 underlying bolt comparisons have 3 side-to-main changes and 18 side-to-side cases. Their two weld-definition views give 6 and 36 entries respectively. All 42 matched views show main-bolt group-maximum accumulation growth, but only 12 show an increase in the node competition index. The group maxima need not be attained at the same material point in different states. There are 5 changed classifications. Three occur in the prescribed finite loading block from weld to bolt. Two occur in the opposite direction for the W3 fixed-normal extreme-excursion mapping. Their signs must not be relabelled as observed crack or fracture sequences. Figure 20 shows why an isolated main-bolt group-maximum amplification factor is insufficient for a node-level conclusion.

## Nominal summaries impose an attainable information-loss bound

Consider two registered weak-sector layouts with equal nominal preload mean and histogram but distinct orientation, 45 degrees and 225 degrees. Any deterministic predictor that uses only these identical summaries must return one common number \(z\). For their saved values \(x\) and \(y\), the triangle inequality gives

\[
\max(|x-z|,|y-z|)\geq |x-y|/2.
\]

The midpoint attains equality. The mean squared error over these two equally weighted entries has the sharp lower bound \((x-y)^2/4\). On the log scale of a positive accumulation the corresponding minimum worst multiplicative factor is \(\exp(|\ln(D_{225}/D_{45})|/2)\).

The 12 related competition-index pairs give worst absolute-error lower bounds from 0.3196872929322448 to 0.4404540143856165. For main-bolt accumulation the multiplicative bound is 3.8873426136378257. This is an information-loss result for the stated nominal input representation, independent of a learning algorithm. It does not claim a fitted model has achieved this bound, nor does it equate nominal and actually retained mean preload. Figure 21 supports inclusion of spatial descriptors in any subsequent decision model without adding an unnecessary AI module.

## Resistance and exposure interact in the saved evaluation

For alternative resistance rule \(R\), registered exposure and response-mapping route \(E\), and the prescribed-block anchor \(E_0\), define

\[
I_{R,E}=[C(R,E)-C(\mathrm{EC3},E)]-[C(R,E_0)-C(\mathrm{EC3},E_0)].
\]

The maximum absolute contrast among the 84 registered evaluations is 2.0108848860687853. A universal additive resistance correction inherited from the finite block therefore cannot reproduce the evaluated spectrum perspectives. This comparison uses dimensionless log ratios within each exposure and does not equate their absolute accumulated magnitudes or durations. Figure 22 reports this interaction across registered assessment routes. Within every route, weld damage is shared by the three resistance scenarios and cancels exactly from the resistance difference. Thus the contrast is unchanged if recomputed from bolt damage alone. The finite-block to spectrum comparison also changes the response mapping, so the result does not isolate an effect of exposure weights alone.

## Weld direction changes the evaluated competition

Sector search maximizes over the registered fixed material directions relative to the weld-toe normal. The fixed-normal evaluation uses the same station at zero relative angle. The 63 paired evaluations yield 18 classification changes. The number of bolt-controlled saved entries changes from 2 with sector search to 20 with the fixed normal. Figure 23 presents this criterion sensitivity without treating it as a change in the underlying finite-element geometry or a different physical experiment.

## An assumed uncertainty interval has an exact classification test

If \(D_{\mathrm b}'\in D_{\mathrm b}[1-\epsilon,1+\epsilon]\) and \(D_{\mathrm w}'\in D_{\mathrm w}[1-\epsilon,1+\epsilon]\) independently for \(0\leq\epsilon<1\), monotonicity gives

\[
C'\in\left[C+\ln\frac{1-\epsilon}{1+\epsilon},\ C-\ln\frac{1-\epsilon}{1+\epsilon}\right].
\]

The smallest symmetric relative interval that can reach a tie is \(\epsilon_*=|D_{\mathrm b}-D_{\mathrm w}|/(D_{\mathrm b}+D_{\mathrm w})=\tanh(|C|/2)\). At an assumed 5 percent interval, the 126 related entries contain 4 bolt-stable, 101 weld-stable and 21 unresolved classifications. At 10 percent these counts are 4, 98 and 24. The smallest tie interval is about 1.0922 percent. These are analytic sensitivity statements, not estimates of actual solver error or probabilistic uncertainty. Figure 24 uses them to identify which conclusions require the strongest independent accuracy evidence.

## A shift toward bolt control and an increase in total severity are different objectives

All 12 spatial pairs have positive \(C_{225}-C_{45}\). Their node-maximum ratios \(D_{\mathrm n,225}/D_{\mathrm n,45}\) range from 0.8304401283722991 to 1.9307579179751595. The eight EC3 or F1 views remain weld-controlled while the node maximum decreases. Four W3 views become main-bolt controlled while it increases. Figure 25 therefore distinguishes a classification target from a severity target. A maintenance recommendation cannot infer the latter from the former alone.

## Three discrete preload levels do not locate a transition threshold

Figure 26 retains all seven exposure and branch perspectives at each resistance definition for sector-search weld assessment. Connecting the three evaluated states shows their ordering only. The saved data do not determine a continuous critical preload, a bifurcation, a relaxation rate or a causal feedback law. Figure 27 compares the ascending and descending memoryless mappings. The largest absolute competition-index difference is 0.00646009467650388. The mappings remain distinct even where the index differences are small. These are not repeat measurements or an independently validated hysteresis law.

## Pointwise accumulation and maximization do not commute

For each fixed material point \(i\), define the normalized accumulated values \(a_i=D_{i,\mathrm{equal}}/1516\) and \(b_i=D_{i,\mathrm{count}}/748835686.076833\). The valid conditional mixture is

\[
M(\lambda)=\max_i\{(1-\lambda)a_i+\lambda b_i\},\qquad 0\leq\lambda\leq1.
\]

The shortcut \(\widehat{M}(\lambda)=(1-\lambda)\max_i a_i+\lambda\max_i b_i\) is an upper bound because each point is bounded by the separate endpoint maxima. At either endpoint, equality holds automatically. For an interior mixture with 0 < λ < 1, equality requires at least one material point that maximizes both endpoint accumulations. The exact pointwise envelope is piecewise linear and convex. Its breakpoints are intersections of fixed material-point lines. A linear-fractional relative gap is monotone or constant on every active segment, so its extremes occur at segment vertices.

The source-contract calculation constructs 67 certified active segments for 48 related population, resistance, branch and preload combinations. Sixteen combinations contain an interior change of controlling material point. Figure 28 evaluates the certified segments at their exact vertices and an augmented near-endpoint grid. The largest relative overestimate is approximately 49.7400 percent for the descending W3 main-bolt evaluation at main-bolt retention 0.30. It occurs within a narrow region near the source-count endpoint that a coarse uniform grid can miss. This establishes a concrete need to accumulate at fixed material points before maximizing. The result is confined to a convex mixture of the two available normalized weight vectors and does not reconstruct arbitrary spectra or sequence-dependent damage.

## Within-population point migration does not imply a group-control reversal

The exact pointwise envelopes were combined for all three populations, three main-bolt retention states, two branches, three bolt-resistance scenarios and two weld-direction definitions. The resulting 36 families have 76 elementary active segments. An independent rational comparison evaluates the sign of the difference between each competing pair of affine envelopes at every segment endpoint. Since that difference is affine inside a segment, the endpoint signs certify the entire interval. All 30 weld-dominant and 6 fixed-normal W3 bolt-dominant families retain their group classification for every mixture weight. No group-control transition occurs in this continuous family despite 16 within-population material-point migrations. Figure 29 presents this supported negative result. A changed local controlling point must not be described as a bolt-weld failure-mode reversal.

## Research advancement and evaluation status

The new analysis advances the representation and decision logic of the existing numerical evidence through an exact three-population decomposition, sharp nominal-feature insufficiency bounds, route-dependent resistance contrasts and an all-point weight-mixture envelope. The algebraic identities are established analytical tools. The study-specific contribution lies in the tested counterexamples, certified all-point envelopes and implications for interpreting these registered cases. None requires an unsupported claim of universal novelty, new experimental specimens, measured service-life loss or a time-dependent failure reversal. MATLAB and Python agreement verifies the implementation covered here. Physical validation and any broader reliability prediction require their own evidence.


## Population-specific and shared multiplicative sensitivity

Figure 30 compares five deterministic perturbation structures using 126 related evaluations. At a ten percent assumed bound, independent perturbations of all three populations leave 24 entries unresolved. Main-only, side-only and weld-only perturbations leave 1, 20 and 21 unresolved entries respectively. A common positive multiplier leaves the competition index unchanged. These are alternative mathematical assumptions, not calibrated uncertainty models.

Equal independent relative intervals on both bolt populations give exactly the same interval for their maximum as multiplying the already aggregated bolt maximum by that interval. Perturbing only the nominally active physical bolt population while holding the runner-up fixed is a different assumption. The current entries agree under bounds through 40 percent but 12 lower bounds differ at 60 and 80 percent because the held-fixed runner-up becomes active. This wide-bound check is a diagnostic counterexample rather than a realistic error estimate. Every nominal top-two population pair contains the weld group, so the minimum tie margin for overall three-population control equals the bolt-to-weld aggregate margin for these 126 entries. This does not exclude swaps between two noncontrolling bolt populations while the weld population remains dominant.

## Weight concentration and hotspot sensitivity along the registered mixture

Figure 31 expresses the exact two-endpoint envelope in terms of total variation distance. The source-to-uniform distance is 0.7940060717740633. The largest occupied source bin carries 0.17093202471505448 of the weight and the first ten carry 0.32850998499924533. The inverse Simpson concentration is equivalent to 28.395185610780118 equally weighted bins, not that many independent specimens.

The 19 exact internal controlling-point switches occur at distances from the source vector ranging from 2.9198864231749464e-6 to 0.02423460080183077. Point switches can therefore occur after a small change along this particular weight path, while the previously verified absence of bolt-to-weld group reversal remains intact. This contrast distinguishes local hotspot stability, group classification and the error introduced by mixing endpoint maxima.
