# Exact phase-shift null test — Binary Box boundary clustering

**Date:** 2026-12-08  
**Parameter under test:** b = 0.01691 u  
**Execution:** GitHub Actions run 47944337031, completed successfully  
**Purpose:** Test whether the selected phase of the factor-of-two mass grid makes the observed element-level isotope crossings unusually numerous or unusually clustered along Z.

## 1. Null construction

Keep every AME2020 nuclide mass and its element assignment fixed. Keep the factor-of-two spacing fixed. Shift only the grid phase:

`b' = b \, 2^\delta,quad 0\le\delta<1`.

For each element, calculate the minimum and maximum of `log2(M/b)`. At phase `delta`, the element crosses a boundary if:

`floor(max(log2(M/b)) - delta) != floor(min(log2(M/b)) - delta)`.

The crossing pattern changes only when `delta` crosses the fractional part of one of those element-level extrema. Therefore the test partitions the entire interval [0,1) at all such breakpoints, evaluates one midpoint per interval, and weights the result by the interval width. This is an exact phase sweep for the supplied mass table, not a Monte Carlo estimate.

Three descriptive statistics are tracked:
1. Number of elements with at least one isotope-box crossing.
2. Number of consecutive-Z runs of crossing elements.
3. Length of the longest consecutive-Z run.

The same procedure is applied separately to all numeric AME2020 masses, non-estimated AME masses only, and NUBASE2020-stable nuclides only.

## 2. Results

### All numeric AME2020 nuclides

- 3,557 nuclide rows, 118 elements, 237 phase intervals.
- At the original phase: 56 crossing elements in four runs of lengths 20, 13, 17 and 6.

| Statistic | Observed at b=0.01691 | Mean over phase | Exact phase probability ≥ observed | Exact phase probability ≤ observed |
|---|---:|---:|---:|---:|
| Crossing elements | 56 | 54.8843 | 0.3771 | 0.8654 |
| Consecutive-Z runs | 4 | 3.5985 | 0.5985 | 1.0000 |
| Longest run | 20 | 20.5133 | 0.5613 | 0.5234 |

The four contiguous blocks are not unusual relative to other phases of the same doubling grid. The observed number of crossings and longest run are close to their phase averages.

### Non-estimated AME2020 masses only

- 2,549 nuclide rows, 110 elements, 220 phase intervals.
- At the original phase: 39 crossing elements in three runs of lengths 18, 9 and 12.

| Statistic | Observed at b=0.01691 | Mean over phase | Exact phase probability ≥ observed | Exact phase probability ≤ observed |
|---|---:|---:|---:|---:|
| Crossing elements | 39 | 43.1031 | 0.9430 | 0.0891 |
| Consecutive-Z runs | 3 | 3.9336 | 1.0000 | 0.1577 |
| Longest run | 18 | 15.0598 | 0.2083 | 0.9189 |

The observed crossing count is below the phase mean, but the lower-tail phase probability is 0.0891. Since no directional hypothesis was pre-registered and the three statistics are related, this is not treated as a significant result. It does not support a special boundary phase.

### NUBASE2020-stable nuclides only

- 253 stable nuclides, 80 elements, 134 phase intervals.
- At the original phase: six crossing elements (H, O, S, Zn, Ga, Ce), in five runs of lengths 1, 1, 1, 2 and 1.

| Statistic | Observed at b=0.01691 | Mean over phase | Exact phase probability ≥ observed | Exact phase probability ≤ observed |
|---|---:|---:|---:|---:|
| Crossing elements | 6 | 6.0026 | 0.6556 | 0.7025 |
| Consecutive-Z runs | 5 | 4.9535 | 0.6234 | 0.6433 |
| Longest run | 2 | 1.8763 | 0.6164 | 0.7402 |

The stable-isotope crossing count is almost exactly the phase expectation. No special alignment is indicated.

## 3. Scientific interpretation

The four Z blocks observed in the full AME2020 data are real descriptive features of the selected mass table and the chosen b-based grid. However, their count, number of runs, and longest run are not unusual when the same factor-of-two grid is shifted through all possible phases while the isotope masses remain fixed.

Thus, the apparent clustering does **not** currently provide independent evidence that the chosen b=0.01691 phase identifies special nuclear families. The result is consistent with a geometric interaction between the ranges of evaluated isotope masses and any phase of a factor-of-two grid.

This test does not challenge the existence of a mathematical doubling representation. It only says that the specific crossing pattern at the chosen phase is not exceptional under this phase-shift comparison. It also does not establish whether the factor-of-two spacing itself has physical meaning.

## 4. Limits

- This is a phase-sensitivity null, not a full physical null model for nuclear masses.
- It holds the isotope inventory fixed and does not model why certain nuclides were evaluated or measured.
- It does not use natural isotopic abundances.
- The reported phase probabilities are exact interval-weighted proportions over the phase parameter, not frequentist p-values from repeated physical experiments.
- The three statistics are related; they should not be treated as three independent confirmatory tests.

## 5. Reproducibility

- Script: [box_boundary_phase_null_test.py](https://github.com/19REKo91/assistant-cloud-memory/blob/main/PROJECTS/nuclear-isotope-audit/scripts/box_boundary_phase_null_test.py)
- Workflow: [ame2020-full-isotope-box-audit.yml](https://github.com/19REKo91/assistant-cloud-memory/blob/main/.github/workflows/ame2020-full-isotope-box-audit.yml)
- Successful run: https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47944337031
- Artifact ID: 16114259490

Artifact outputs:
- `box_boundary_phase_null_summary.json`
- `box_boundary_phase_null_intervals.csv`
- `box_boundary_phase_null_report.md`
