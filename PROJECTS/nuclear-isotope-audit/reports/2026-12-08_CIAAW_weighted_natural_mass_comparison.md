# CIAAW 2024 weighted natural mass vs isotope-level Binary Box comparison

**Date:** 2026-12-08  
**Model branch:** Binary Box v6.2 / b = 0.01691 u  
**Status:** Completed descriptive audit and conservative range-envelope sensitivity; covariance-aware abundance-uncertainty propagation remains open.

## Question tested

For each element with point-valued CIAAW 2024 representative isotope abundances, does the abundance-weighted natural atomic mass fall in the same binary mass box as the most abundant isotope?

This is a comparison of two mass representations. The weighted value is an element-level average derived from isotopic composition; it is **not** the mass of a separate physical isotope or nucleus.

## Sources and calculation

- CIAAW, *Isotopic Compositions of the Elements 2024*: https://www.ciaaw.org/isotopic-abundances.htm
- CIAAW, *Standard Atomic Weights 2024*: https://www.ciaaw.org/atomic-weights.htm
- AME2020 ground-state atomic masses, parsed from the repository's `mass_1.mas20` source table.

For each eligible element:

\[
M_{\rm weighted}=\frac{\sum_i a_i M_i}{\sum_i a_i}
\]

where (a_i) is the CIAAW representative abundance and (M_i) is the AME2020 atomic mass of isotope (i). Abundances were normalized within each element before weighting. The Binary Box equations and (b=0.01691\,u) were unchanged.

### Source parsing and coverage checks

The CIAAW HTML source contains malformed table markup: several new isotope groups begin with a `<td rowspan=...>` but omit the opening `<tr>`. The parser repairs only that missing row boundary before extracting the data.

Verified extraction:
- 298 isotope records across all 92 elements, Z=1–92.
- 298 unique (Z,A) pairs; no duplicates.
- 253 point-valued isotope abundance records with matching AME2020 masses.
- 70 elements eligible for a point-valued weighted-mass calculation.
- 14 elements excluded because CIAAW reports ranges rather than point abundances: H, Li, B, C, N, O, Mg, Si, S, Cl, Ar, Br, Tl, Pb.
- 8 elements have no representative natural abundance entry in this table: Tc, Pm, Po, At, Rn, Fr, Ra, Ac.
- No eligible isotope row was missing an AME2020 mass.

No midpoint was invented for range-valued abundances.

## Results

| Measure | Result |
|---|---:|
| Eligible elements | 70 |
| Weighted mass in same box as most abundant isotope | 69 |
| Weighted mass in a different box | 1 |
| Weighted masses within CIAAW 2024 standard-weight uncertainty/interval | 70 / 70 |
| Range-composition elements excluded | 14 |
| Other excluded isotope rows | 0 |

The abundance sums for the point-valued compositions ranged from 1.00000 to 1.00011 before normalization.

### The one box crossing: gallium (Ga)

| Quantity | Most abundant isotope | Weighted natural mass |
|---|---:|---:|
| Representation | Ga-69 | CIAAW-weighted Ga composition |
| Mass (u) | 68.925574 | 69.723066 |
| Box number n | 11 | 12 |
| L (u) | 34.63168 | 69.26336 |
| U (u) | 69.26336 | 138.52672 |
| P (%) | 99.024632 | 0.663707 |

The weighted value is 0.459706 u above the boundary at 69.26336 u. It therefore falls in box 12, while Ga-69 itself is in box 11.

The weighted result, 69.723066 u, agrees with the CIAAW standard atomic weight 69.723(1) u; the difference is +0.000066 u, within the stated uncertainty.

## Sensitivity of the 14 range-valued compositions

The 14 elements excluded from the point-valued weighted-average sample were analyzed separately. For every isotope, its CIAAW abundance interval \\[l_i,u_i\\] was retained, with the additional constraint \\(\\sum_i a_i=1\\). The minimum and maximum weighted masses were found by assigning the remaining abundance first to the lowest-mass or highest-mass isotopes, respectively. This is the exact linear extremum under those interval and sum constraints.

| Element | Feasible weighted mass range (u) | Box across full range | P range (%) |
|---|---:|---:|---:|
| H | 1.007835–1.008107 | 5 | 86.2498–86.3000 |
| Li | 6.937935–6.996987 | 8 | 60.2679–61.6320 |
| B | 10.806046–10.820992 | 9 | 24.8111–24.9837 |
| C | 12.009632–12.011639 | 9 | 38.7127–38.7359 |
| N | 14.006434–14.007281 | 9 | 61.7760–61.7858 |
| O | 15.999034–15.999766 | 9 | 84.7907–84.7992 |
| Mg | 24.303953–24.306950 | 10 | 40.3568–40.3741 |
| Si | 28.084001–28.085998 | 10 | 62.1868–62.1983 |
| S | 32.058987–32.075983 | 10 | 85.1425–85.2407 |
| Cl | 35.446148–35.458130 | 11 | 2.3518–2.3864 |
| Ar | 39.793705–39.962383 | 11 | 14.9055–15.3926 |
| Br | 79.901329–79.907323 | 12 | 15.3587–15.3674 |
| Tl | 204.382011–204.385014 | 13 | 47.5398–47.5419 |
| Pb | 206.093736–207.935108 | 13 | 48.7754–50.1047 |

Results:
- 14/14 interval systems were feasible under the stated constraints.
- 14/14 retained one box number throughout their full calculated mass envelope.
- 0/14 crossed a binary box boundary.
- For 13 elements, one isotope is guaranteed to remain the most abundant using the individual abundance bounds. Pb has no guaranteed most-abundant isotope under those bounds, but its weighted mass remains in box 13 throughout.

**Important limitation:** the calculation treats each isotope's published abundance interval as an independent bound and imposes only the sum-to-one condition. CIAAW abundance ranges may be correlated and the extreme combinations need not occur in real normal material. The resulting mass envelope is therefore a conservative mathematical sensitivity bound, not a claim that every endpoint combination is physically attainable. For Pb, the lower mathematical envelope extends slightly below the CIAAW standard atomic-weight interval; this is consistent with the relaxed, non-covariance-aware constraints and should not be read as a contradiction of CIAAW's evaluated interval.

## Ga abundance-uncertainty sensitivity

Ga has two representative isotope fractions:
- Ga-69: 0.60108(50)
- Ga-71: 0.39892(50)

The two fractions sum to 1.00000. With only two isotope fractions and the sum fixed, their abundance errors are perfectly anticorrelated. Using the reported standard uncertainty (u(a)=0.00050):

\[
u(M_{\rm weighted})=|M_{71}-M_{69}|\,u(a)=0.0009996\,u
\]

| Quantity | Result |
|---|---:|
| Weighted mass | 69.723066 u |
| Standard uncertainty from abundance | 0.0009996 u |
| Approximate 95% interval (normal approximation) | 69.721107–69.725025 u |
| Lower boundary of box 12 | 69.26336 u |
| Distance from weighted mean to boundary | 0.459706 u |
| Boundary distance in standard uncertainties | 459.9 |
| Box unchanged across 1σ and approximate 95% interval | Yes |

Thus the Ga crossing is not explained by the reported abundance uncertainty or rounding of the representative fractions. This focused calculation assumes the two-isotope sum constraint and does not propagate isotope-mass uncertainties. It does not establish any physical nuclear mechanism.

## ±1σ abundance-envelope sensitivity for point-valued compositions

For the 49 multi-isotope elements for which CIAAW reports a standard uncertainty for every listed isotope fraction, a component-wise envelope was formed using (a_i-u_i \le a_i' \le a_i+u_i), clipped to [0,1], with \\(\sum_i a_i'=1\\). The weighted-mass minimum and maximum were calculated under those constraints.

- 49/49 envelope systems were feasible.
- 49/49 retained the same box number as the nominal weighted mass.
- 0/49 envelopes crossed a binary box boundary.
- The closest envelope to a box boundary was He, whose upper envelope remained 0.326357 u below the upper boundary of box 7.
- The 21 remaining point-valued elements are single-isotope entries with no CIAAW abundance uncertainty reported; their representative composition is fixed at the listed single isotope in this comparison.

This is a component-wise sensitivity envelope, **not** a joint 68% confidence region: the covariance among three or more isotope abundances is not known here. It must not be interpreted as a full probabilistic uncertainty propagation. Ga receives the separate two-isotope covariance treatment above.

## Independent consistency check

All 70 calculated weighted masses fall within the corresponding CIAAW 2024 standard atomic-weight uncertainty or interval. This is a strong check that the abundance rows, isotope-to-mass matching, and weighted-average arithmetic are internally consistent.

It is **not** an independent physical validation of the Binary Box model: the isotopic compositions and standard atomic weights are both CIAAW evaluations, and the weighted average is expected to reproduce the standard atomic weight.

## Limitations and interpretation

1. CIAAW abundance uncertainties and their covariance/correlation structure have not yet been propagated. This pass uses representative point values and renormalizes their rounded sum.
2. Elements with range-valued compositions were excluded rather than assigned arbitrary midpoints. A later sensitivity analysis should treat their abundance ranges jointly and respect the constraint that fractions sum to one.
3. The 70-element sample is not the full periodic table; it is the subset with point-valued CIAAW compositions and complete AME2020 masses.
4. A box difference between a weighted atomic mass and one isotope mass is a mathematical boundary crossing. It does not by itself identify a nuclear mechanism or establish a new isotope-level physical state.
5. The result does not alter or recalibrate the reference value (b), and it does not modify the v6.2 reference equations.

## Method note on missing abundance correlations

The remaining uncertainty limitation is substantive, not merely a missing column in the CIAAW table. The `CIAAWconsensus` package documentation states that for elements with four or more isotopes, the uncertainty of isotope ratios cannot be uniquely inferred from marginal abundance values and their standard uncertainties alone when correlations are unknown; its method uses Monte Carlo mapping of possible correlations. See the [package reference manual](https://cran.r-project.org/web/packages/CIAAWconsensus/refman/CIAAWconsensus.html) and its [abundances-to-ratios method](https://cran.r-project.org/web/packages/CIAAWconsensus/CIAAWconsensus.pdf).

This is a methodological reference only. The package's documented default mass data are historical (e.g. 2016), so it has **not** been treated as a direct covariance dataset for the CIAAW 2024 table in this audit. CIAAW's [historical abundance page](https://www.ciaaw.org/historical-isotopic-abundances.htm) confirms that representative abundances and their uncertainties are intended to be consistent with standard atomic weights and their uncertainties.

## Reproducibility

- Script: `PROJECTS/nuclear-isotope-audit/scripts/ciaaw_weighted_natural_mass_test.py`
- Workflow: `.github/workflows/ciaaw-weighted-natural-mass-test.yml`
- Successful GitHub Actions run: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47948982025
- Artifact: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47948982025/artifacts/16116363445

Primary outputs:
- `ciaaw_raw_parsed_html_table.csv`
- `ciaaw_isotope_level_inputs.csv`
- `ciaaw_weighted_mass_vs_major_isotope.csv`
- `ciaaw_weighted_mass_vs_standard_atomic_weight.csv`
- `ciaaw_exclusions_and_ranges.csv`
- `ciaaw_range_composition_box_sensitivity.csv`
- `ga_weighted_mass_abundance_uncertainty_check.csv`
- `ciaaw_point_abundance_1sigma_envelope_box_sensitivity.csv`
- `report.md`


## Additional method review: covariance reconstruction

A separate source-code review of `CIAAWconsensus::abundances2ratios` found that its visible candidate-acceptance checks constrain pairwise correlations to [−1,+1] but do not explicitly test positive semidefiniteness (PSD). A synthetic independent translation of the candidate-generation/completion logic produced a candidate satisfying the abundance-sum constraint and pairwise correlation bounds while retaining a negative eigenvalue. The package also selects the candidate with the largest mean isotope-ratio uncertainty among accepted candidates, rather than returning a calibrated central covariance estimate.

Accordingly, the package is not applied directly to CIAAW 2024. The component-wise ±1σ envelopes and range envelopes reported above remain sensitivity analyses, not joint confidence regions. See the separate [CIAAWconsensus algorithm review](./2026-12-08_CIAAWconsensus_algorithm_review.md).
