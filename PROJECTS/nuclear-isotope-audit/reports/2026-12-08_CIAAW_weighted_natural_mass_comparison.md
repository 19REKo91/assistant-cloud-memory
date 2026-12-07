# CIAAW 2024 weighted natural mass vs isotope-level Binary Box comparison

**Date:** 2026-12-08  
**Model branch:** Binary Box v6.2 / b = 0.01691 u  
**Status:** Completed descriptive audit; abundance-uncertainty propagation remains open.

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

## Independent consistency check

All 70 calculated weighted masses fall within the corresponding CIAAW 2024 standard atomic-weight uncertainty or interval. This is a strong check that the abundance rows, isotope-to-mass matching, and weighted-average arithmetic are internally consistent.

It is **not** an independent physical validation of the Binary Box model: the isotopic compositions and standard atomic weights are both CIAAW evaluations, and the weighted average is expected to reproduce the standard atomic weight.

## Limitations and interpretation

1. CIAAW abundance uncertainties and their covariance/correlation structure have not yet been propagated. This pass uses representative point values and renormalizes their rounded sum.
2. Elements with range-valued compositions were excluded rather than assigned arbitrary midpoints. A later sensitivity analysis should treat their abundance ranges jointly and respect the constraint that fractions sum to one.
3. The 70-element sample is not the full periodic table; it is the subset with point-valued CIAAW compositions and complete AME2020 masses.
4. A box difference between a weighted atomic mass and one isotope mass is a mathematical boundary crossing. It does not by itself identify a nuclear mechanism or establish a new isotope-level physical state.
5. The result does not alter or recalibrate the reference value (b), and it does not modify the v6.2 reference equations.

## Reproducibility

- Script: `PROJECTS/nuclear-isotope-audit/scripts/ciaaw_weighted_natural_mass_test.py`
- Workflow: `.github/workflows/ciaaw-weighted-natural-mass-test.yml`
- Successful GitHub Actions run: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47948080638
- Artifact: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47948080638/artifacts/16116977070

Primary outputs:
- `ciaaw_raw_parsed_html_table.csv`
- `ciaaw_isotope_level_inputs.csv`
- `ciaaw_weighted_mass_vs_major_isotope.csv`
- `ciaaw_weighted_mass_vs_standard_atomic_weight.csv`
- `ciaaw_exclusions_and_ranges.csv`
- `report.md`
