# NUBASE2020 non-ground nuclear states — Binary Box audit

**Date:** 2026-12-08  
**Parameter:** b = 0.01691 u  
**Execution:** GitHub Actions run 47944695655  
**Scope:** NUBASE2020 non-ground-state records with numeric state mass excess, kept separate from AME2020 ground-state isotope masses.

## 1. Why this audit was added

AME2020 mass_1.mas20 provides ground-state atomic masses. NUBASE2020 also lists non-ground nuclear states, including isomers, excited levels, resonances and IAS. These are not extra isotope mass numbers: each state belongs to an existing (Z,A) nuclide.

To extend the box audit without mixing unlike records, each NUBASE non-ground state was processed separately using its own NUBASE mass excess:

`M_state(u) = A + ME_state(keV) / 931494.10242`.

The resulting state mass was compared with the AME2020 ground-state mass for the same (Z,A) key. NUBASE values carrying the estimated marker remain flagged.

## 2. Coverage and results

| Measure | Result |
|---|---:|
| NUBASE non-ground-state records | 2,229 |
| Records with numeric state mass excess | 2,213 |
| Records without numeric state mass excess | 16 |
| Numeric state mass excess marked estimated | 354 |
| Numeric state mass excess not marked estimated | 1,859 |
| Non-ground states with matching AME ground-state key | 2,229 / 2,229 |
| Non-ground states changing box index relative to ground state | 0 / 2,213 |
| Non-ground states remaining in the ground-state box | 2,213 / 2,213 |
| Binary Box invariant violations | 0 |

The 16 records without numeric state mass excess are listed separately and are not assigned a box.

## 3. Stability of the box index

No one of the 2,213 calculated non-ground-state masses changed the integer box index n relative to its corresponding AME2020 ground-state nuclide.

- The nearest calculated non-ground-state mass is still **91,700.955 keV** from its nearest box boundary.
- The maximum absolute change in P is **0.681835 percentage points**.
- The median absolute change in P is **0.000503 percentage points**.

The result is consistent with the width of the binary boxes being much larger than the mass shifts represented by these NUBASE non-ground states. The integer box index is robust to the state-mass shifts in this dataset, while the within-box coordinate P can move slightly.

This does not imply that excitation energy is zero or physically unimportant. It only reports the effect on these two specific geometric coordinates.

## 4. Important data-quality distinctions

1. The 2,229 NUBASE records are non-ground states, not 2,229 additional isotope mass numbers.
2. The 2,213 numeric state masses are calculated from NUBASE state mass excess, not from AME2020 measured ground-state masses.
3. Of those 2,213 values, 354 carry the NUBASE estimated marker and remain flagged.
4. Sixteen states have no numeric mass excess and were not assigned a mass-box position.
5. NUBASE non-ground-state coding includes multiple types of states (isomers, levels, resonances and IAS). This report does not relabel all of them as isomers.
6. NUBASE excitation-energy values are retained in the output, but the state mass calculation uses the state's own mass excess. Some excitation-energy fields can be negative or unavailable; they are not silently converted into positive excitation energies.

## 5. Interpretation

For the available non-ground-state mass records, adding the state inventory does not change any element's nuclide box index. Therefore the earlier 56/118 full-AME crossing count is not missing a hidden set of state-level box transitions within these 2,213 records.

This is a robustness result about the integer box coordinate n. It does not validate b as a physical constant, establish a mechanism for nuclear excitation, or demonstrate that the P coordinate has a causal physical interpretation.

## 6. Reproducibility

- Script: [nubase_excited_state_box_audit.py](https://github.com/19REKo91/assistant-cloud-memory/blob/main/PROJECTS/nuclear-isotope-audit/scripts/nubase_excited_state_box_audit.py)
- Workflow: [ame2020-full-isotope-box-audit.yml](https://github.com/19REKo91/assistant-cloud-memory/blob/main/.github/workflows/ame2020-full-isotope-box-audit.yml)
- Successful run: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47944695655
- Artifact ID: 16115841508

Outputs:
- `nubase2020_non_ground_state_box_positions.csv`
- `nubase2020_non_ground_states_without_numeric_mass.csv`
- `nubase2020_non_ground_state_box_summary.json`
- `nubase2020_non_ground_state_box_report.md`
