# Full AME2020 isotope audit — Binary Box v6.2

Date: 2026-12-08  
Status: completed on GitHub Actions  
Scope: independent isotope-mass coverage and sensitivity audit; v6.2 source and v6.1.1 outputs were not modified.

## 1. Data source and scope

The audit downloads both published AME2020 and NUBASE2020 tables from the IAEA Atomic Mass Data Center mirror:

- AME2020 mass table: https://www-nds.iaea.org/amdc/ame2020/mass_1.mas20.txt
- NUBASE2020 state table: https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt
- Original AME2020 reference page: https://www.anl.gov/phy/reference/ame-2020-mass1mas20
- The AME file identifies its fixed-width format, states that `#` marks estimated values and `*` marks non-calculable values. NUBASE documents the ground-state index (i=0), isomer/level state indices, half-life, and decay fields.
- AME2020 SHA-256: `e8599c6d7f724fac91934e59f1b9de8fb8f63e820f4b39456b790665ed2a3307`
- NUBASE2020 SHA-256: `1585a5eea86c5e17e90307c7e6e786d060049c4039e392a261ff6db977df9859`

The script includes every AME2020 table entry for Z=1–118 that has a numeric atomic mass. This is the full numeric mass-table coverage, not a claim to include every possible nuclide, every isomeric state, or nuclides outside the AME2020 evaluation.

## 2. Coverage results

| Measure | Result |
|---|---:|
| Numeric AME2020 nuclide rows | 3,557 |
| Elements covered | 118 / 118 |
| Missing Z values | 0 |
| Duplicate (Z,A) keys | 0 |
| Rows without numeric atomic mass | 0 |
| Masses marked estimated in the atomic-mass field (#) | 1,008 |
| Rows with # somewhere in any AME field | 1,230 |
| A range | 1–295 |
| NUBASE2020 state records (Z=1–118) | 5,786 |
| NUBASE ground-state records | 3,557 |
| NUBASE non-ground-state records (isomers/levels/resonances/IAS) | 2,229 |
| AME ground states matched to NUBASE ground states | 3,557 / 3,557 |
| NUBASE ground states without AME numeric mass | 0 |
| AME nuclides without NUBASE ground-state record | 0 |

Important correction: the first parser version counted every `#` anywhere in an AME row as an estimated atomic mass. That was too broad because `#` can occur in other fields. The parser was corrected to classify the atomic mass from its own fields, and its estimated-mass flag agrees with the curated table on all 2,549 overlapping ground-state records (2,549/2,549).

## 3. Cross-check against existing data and v6.2

| Check | Result |
|---|---:|
| Existing curated ground-state records matched to AME2020 | 2,549 |
| Maximum absolute mass difference on those matches | 5.684341886080802e-14 u |
| Curated mass differences greater than 1e-12 u | 0 |
| AME atomic-mass estimate-marker agreement | 2,549 / 2,549 |
| v6.2 selected isotopes found in AME2020 | 118 / 118 |
| Maximum absolute difference for the 118 selected masses | 7.105427357601002e-15 u |
| Binary-box invariant violations (L ≤ M < U) | 0 |

The box calculation uses the v6.2 guard exactly: `floor(log2(M/b) + 1e-9)`, with b=0.01691 u. The 118 selected masses produce the same box indices with or without the guard, so the previous independent C_Z sensitivity calculation is not changed by that numerical detail.

## 4. Isotope sensitivity findings

| Measure | Result |
|---|---:|
| Elements whose included AME nuclides span multiple boxes | 56 |
| Elements whose included AME nuclides remain in one box | 62 |
| Nuclides with P < 1% | 55 |
| Nuclides with P > 99% | 36 |

The full audit produces 3,557 one-isotope substitution scenarios for C_Z, with 419,726 cumulative output rows. Each scenario replaces the v6.2 selected isotope for one element with one AME2020 nuclide and recomputes the cumulative C_Z sequence. It is a sensitivity experiment, not a claim that all isotopes of an element coexist in one atom or should be combined into one elemental mass.

The v6.2 reference C_Z endpoint remains 41.97061598251149%. The full NUBASE2020 crosswalk confirms that every one of the 3,557 AME ground-state nuclides has exactly one matching NUBASE ground-state record; there are no duplicate ground-state keys or unmatched ground states.

## 5. Full NUBASE2020 ground-state crosswalk and stable isotopes

The full NUBASE2020 table was parsed independently. Its 5,786 records contain 3,557 ground-state records and 2,229 non-ground-state records (isomers, levels, resonances and IAS as identified by NUBASE state coding). All 3,557 NUBASE ground-state keys match the 3,557 numeric AME2020 ground-state mass rows, with no duplicates and no unmatched records. The non-ground-state records are preserved separately in the state inventory; they are not assigned the AME ground-state mass.

Across the complete AME–NUBASE ground-state crosswalk:

- 253 nuclide rows are labeled stable by NUBASE2020.
- They cover 80 elements.
- Six elements have stable isotopes spanning more than one binary box:

| Element | Stable isotope count in matched records | Box n values |
|---|---:|---|
| H | 2 | 5, 6 |
| O | 3 | 9, 10 |
| S | 4 | 10, 11 |
| Zn | 5 | 11, 12 |
| Ga | 2 | 11, 12 |
| Ce | 4 | 12, 13 |

This is now a full NUBASE2020 ground-state stability crosswalk for the AME2020 mass-table coverage, not merely the previous 2,549-record curated subset.

## 6. Interpretation

The data expansion from 2,549 to 3,557 numeric AME2020 entries is successful and covers every element from Z=1 to Z=118. The parser was checked against all 2,549 curated overlap records and all 118 v6.2 selected isotope masses. The basic box inequalities passed for every included nuclide.

The new results confirm that isotope choice can change an element's box index: 56 elements span multiple boxes across the included AME2020 nuclides. That is a demonstrated sensitivity of the mass-position representation, not by itself evidence that the model is wrong or that the box boundaries have a physical causal meaning.

The AME2020–NUBASE2020 ground-state crosswalk is complete. A separate future branch may calculate approximate isomeric masses from NUBASE excitation energies, but those must remain distinct from ground-state atomic masses and must not be silently mixed into the present isotope-position analysis. Estimated AME masses should remain visibly separated from experimental masses in any scientific interpretation.

## 7. Reproducibility

- AME2020 audit script: https://github.com/19REKo91/assistant-cloud-memory/blob/main/PROJECTS/nuclear-isotope-audit/scripts/ame2020_full_isotope_box_audit.py
- NUBASE2020 crosswalk script: https://github.com/19REKo91/assistant-cloud-memory/blob/main/PROJECTS/nuclear-isotope-audit/scripts/nubase2020_full_ground_state_crosswalk.py
- GitHub Actions workflow: https://github.com/19REKo91/assistant-cloud-memory/blob/main/.github/workflows/ame2020-full-isotope-box-audit.yml
- Successful combined run: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47942678030
- Artifact: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47942678030/artifacts/16114621906

The artifact contains the exact downloaded AME2020 source file, full nuclide positions, element sensitivity summary, selected-isotope reconciliation, C_Z substitution table, excluded-row report, and machine-readable summary.
