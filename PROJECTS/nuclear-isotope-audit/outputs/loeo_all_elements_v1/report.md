# Full-table leave-one-element-out validation: P vs A (NUBASE2020)

## Frozen protocol
- Input: PROJECTS/nuclear-isotope-audit/outputs/nubase2020_v3_1_published/nubase_ground_states_v3_1.csv; ground-state records in source: 3558.
- Eligible isotope records: 2272 across 110 elements.
- Eligibility: State_Type=GROUND, Mass_Status=REPORTED_UNFLAGGED, positive numeric Half_Life_Seconds, valid A/Z/N/P.
- Target: log10(Half_Life_Seconds).
- Each element is held out in turn; all its eligible isotopes are predicted without training on that element.
- Feature standardization is fitted on training data only.
- Ridge regression with fixed alpha=1.0; no hyperparameter tuning, feature selection, or threshold selection on held-out folds.
- N parity is coded as 0 for even N and 1 for odd N.

## Aggregate held-out performance (micro-averaged MAE)

| Model | Features | MAE (dex) | Approx. multiplicative error factor |
|---|---|---:|---:|
| Training mean | none | 2.730708 | 538 |
| A/Z/parity | A, Z, parity(N) | 2.662879 | 460 |
| P/Z/parity | P, Z, parity(N) | 2.660606 | 458 |
| A/Z/parity/P | A, Z, parity(N), P | 2.675545 | 474 |

## Fold-level results

| Held-out element | n | MAE mean | MAE A/Z/parity | MAE P/Z/parity | MAE A/Z/parity/P |
|---|---:|---:|---:|---:|---:|
| Ac | 32 | 2.7421 | 3.4994 | 3.4659 | 3.4716 |
| Ag | 28 | 1.4960 | 1.6932 | 1.5324 | 1.6902 |
| Al | 14 | 2.8719 | 2.1310 | 2.0585 | 2.1502 |
| Am | 10 | 3.6290 | 2.2811 | 2.5440 | 2.3547 |
| Ar | 14 | 2.7073 | 2.7057 | 2.6742 | 2.6188 |
| As | 22 | 1.9677 | 2.2560 | 2.1650 | 2.1986 |
| At | 34 | 2.2755 | 2.8327 | 2.8139 | 2.8278 |
| Au | 31 | 1.9871 | 1.8467 | 2.0168 | 1.8583 |
| B | 12 | 11.4109 | 9.6336 | 9.4161 | 9.6195 |
| Ba | 27 | 1.7838 | 1.8464 | 1.8478 | 1.9862 |
| Be | 10 | 13.4156 | 12.5272 | 12.3928 | 12.4646 |
| Bh | 2 | 3.3263 | 5.4577 | 5.3001 | 5.2471 |
| Bi | 32 | 2.0783 | 1.8474 | 1.9289 | 1.8523 |
| Bk | 9 | 4.1138 | 2.2561 | 2.5844 | 2.3661 |
| Br | 23 | 1.8660 | 2.1690 | 2.0465 | 2.0886 |
| C | 12 | 4.6725 | 3.7077 | 3.6822 | 3.7583 |
| Ca | 15 | 3.0137 | 2.5194 | 2.5498 | 2.5338 |
| Cd | 28 | 1.7627 | 1.8770 | 1.6774 | 1.8429 |
| Ce | 22 | 1.8788 | 1.9457 | 1.9042 | 2.0798 |
| Cf | 14 | 3.9789 | 2.8688 | 3.0620 | 2.9172 |
| Cl | 14 | 2.2734 | 1.9410 | 1.9073 | 1.8944 |
| Cm | 18 | 5.0539 | 3.9095 | 4.0888 | 3.9589 |
| Co | 21 | 2.8832 | 2.5668 | 2.5400 | 2.5585 |
| Cr | 17 | 2.2187 | 1.8128 | 1.7752 | 1.7860 |
| Cs | 33 | 2.3147 | 2.3660 | 2.4624 | 2.5942 |
| Cu | 23 | 1.6328 | 1.5340 | 1.5772 | 1.6957 |
| Db | 3 | 1.7061 | 3.7751 | 3.5887 | 3.5811 |
| Ds | 2 | 5.5072 | 7.7879 | 7.6039 | 7.5561 |
| Dy | 20 | 2.0610 | 1.8709 | 1.8653 | 1.8118 |
| Er | 21 | 1.6542 | 1.4399 | 1.5240 | 1.4075 |
| Es | 7 | 3.5913 | 2.2704 | 2.5032 | 2.3411 |
| Eu | 27 | 2.6375 | 2.6190 | 2.6054 | 2.5779 |
| F | 15 | 7.5792 | 6.5928 | 6.5095 | 6.5370 |
| Fe | 16 | 2.9562 | 2.8106 | 2.8222 | 2.8151 |
| Fm | 11 | 2.2921 | 1.3757 | 1.5397 | 1.4232 |
| Fr | 37 | 2.0294 | 3.1477 | 3.0188 | 3.1184 |
| Ga | 23 | 1.7364 | 1.8430 | 1.7811 | 1.8976 |
| Gd | 22 | 3.3312 | 3.3284 | 3.2505 | 3.3031 |
| Ge | 19 | 1.9423 | 2.1825 | 2.1219 | 2.2620 |
| H | 4 | 19.4447 | 18.4787 | 18.3491 | 18.4574 |
| He | 6 | 16.0521 | 14.1494 | 14.0116 | 14.1826 |
| Hf | 24 | 2.2042 | 1.9913 | 2.1246 | 2.0054 |
| Hg | 29 | 2.0671 | 2.1210 | 2.2805 | 2.1465 |
| Ho | 27 | 1.4405 | 1.2455 | 1.3205 | 1.2354 |
| Hs | 3 | 3.6391 | 5.8348 | 5.6497 | 5.6210 |
| I | 33 | 2.3476 | 2.3777 | 2.4962 | 2.5281 |
| In | 32 | 1.9563 | 2.0837 | 1.8849 | 2.0462 |
| Ir | 29 | 1.8419 | 1.7549 | 1.9005 | 1.7728 |
| K | 17 | 2.6270 | 2.5434 | 2.5101 | 2.5250 |
| Kr | 21 | 2.4453 | 2.6553 | 2.4850 | 2.6061 |
| La | 27 | 2.2633 | 2.3717 | 2.3946 | 2.6107 |
| Li | 7 | 14.3886 | 12.4619 | 12.3696 | 12.5245 |
| Lr | 4 | 0.8861 | 2.9232 | 2.7085 | 2.7454 |
| Lu | 28 | 2.3781 | 2.1343 | 2.2430 | 2.1378 |
| Md | 7 | 1.4362 | 1.5988 | 1.5345 | 1.5294 |
| Mg | 16 | 3.2777 | 2.1870 | 2.1072 | 2.1928 |
| Mn | 20 | 2.9986 | 2.5051 | 2.4560 | 2.4595 |
| Mo | 20 | 1.6711 | 1.8146 | 1.6860 | 1.7915 |
| Mt | 1 | 4.5400 | 6.7872 | 6.6279 | 6.5544 |
| N | 12 | 5.9291 | 4.6272 | 4.6609 | 4.7834 |
| Na | 16 | 5.2412 | 4.3220 | 4.1786 | 4.2424 |
| Nb | 27 | 2.7332 | 2.7678 | 2.6028 | 2.7392 |
| Nd | 24 | 1.4461 | 1.5530 | 1.4579 | 1.6425 |
| Ne | 14 | 5.3330 | 4.2302 | 4.0946 | 4.1225 |
| Ni | 17 | 2.9578 | 2.8277 | 2.9581 | 3.0039 |
| No | 7 | 0.8179 | 2.2431 | 1.9477 | 2.0724 |
| Np | 21 | 4.3902 | 4.3320 | 4.3771 | 4.3058 |
| O | 13 | 7.3149 | 6.5527 | 6.5271 | 6.5391 |
| Os | 26 | 2.5158 | 2.2860 | 2.4880 | 2.3079 |
| P | 15 | 2.1166 | 1.6414 | 1.6597 | 1.7262 |
| Pa | 28 | 3.7338 | 4.0897 | 4.1139 | 4.0604 |
| Pb | 34 | 2.5421 | 2.3305 | 2.5102 | 2.3401 |
| Pd | 26 | 2.1176 | 2.2006 | 2.1006 | 2.1840 |
| Pm | 29 | 2.0012 | 2.0195 | 1.9477 | 2.0179 |
| Po | 37 | 2.9876 | 3.2896 | 3.3121 | 3.2916 |
| Pr | 29 | 1.2748 | 1.3299 | 1.2705 | 1.4295 |
| Pt | 29 | 2.6662 | 2.4929 | 2.6809 | 2.5067 |
| Pu | 19 | 4.6824 | 3.5801 | 3.7759 | 3.6241 |
| Ra | 34 | 2.8428 | 3.5445 | 3.5507 | 3.5219 |
| Rb | 29 | 2.7016 | 2.8366 | 2.6729 | 2.8023 |
| Re | 30 | 2.2520 | 2.0841 | 2.2300 | 2.1054 |
| Rf | 4 | 2.6093 | 4.7253 | 4.4818 | 4.5429 |
| Rh | 28 | 1.8155 | 1.9276 | 1.7473 | 1.9008 |
| Rn | 37 | 2.3709 | 2.8766 | 2.8576 | 2.8645 |
| Ru | 22 | 1.8493 | 1.9081 | 1.7949 | 1.8894 |
| S | 13 | 2.0532 | 1.4513 | 1.4176 | 1.4278 |
| Sb | 31 | 1.8362 | 1.8880 | 1.9729 | 1.9861 |
| Sc | 19 | 2.5114 | 2.3022 | 2.2470 | 2.2782 |
| Se | 19 | 2.2286 | 2.5024 | 2.3704 | 2.4599 |
| Sg | 3 | 3.5204 | 5.6541 | 5.4527 | 5.4557 |
| Si | 14 | 2.6274 | 1.6845 | 1.7559 | 1.8736 |
| Sm | 24 | 2.7813 | 2.7868 | 2.6703 | 2.7383 |
| Sn | 25 | 2.0488 | 2.1379 | 2.1782 | 2.2024 |
| Sr | 24 | 2.3383 | 2.5368 | 2.4062 | 2.4889 |
| Ta | 28 | 1.8780 | 1.6073 | 1.7451 | 1.6027 |
| Tb | 28 | 2.3486 | 2.2348 | 2.2372 | 2.2116 |
| Tc | 28 | 2.5691 | 2.6826 | 2.5755 | 2.6680 |
| Te | 28 | 2.3474 | 2.3544 | 2.3990 | 2.4365 |
| Th | 29 | 4.3952 | 4.6699 | 4.6981 | 4.6426 |
| Ti | 15 | 2.4541 | 1.9344 | 1.9081 | 1.9195 |
| Tl | 34 | 1.6061 | 1.6224 | 1.7116 | 1.6351 |
| Tm | 27 | 1.9109 | 1.6578 | 1.7397 | 1.6344 |
| U | 24 | 5.9621 | 5.8070 | 5.9144 | 5.8053 |
| V | 19 | 2.4367 | 1.9875 | 1.9140 | 1.9496 |
| W | 25 | 1.8060 | 1.5894 | 1.7345 | 1.5910 |
| Xe | 29 | 1.9307 | 1.9458 | 2.0286 | 2.1251 |
| Y | 24 | 2.0241 | 2.2650 | 2.0960 | 2.2230 |
| Yb | 20 | 1.5363 | 1.2858 | 1.4003 | 1.2629 |
| Zn | 20 | 1.7855 | 1.8413 | 1.8028 | 1.9282 |
| Zr | 20 | 2.4246 | 2.6144 | 2.4465 | 2.5816 |

## Exclusions and interpretation
- Excluded non-ground-state rows: 0.
- Excluded ground-state rows without REPORTED_UNFLAGGED mass: 1008.
- Excluded rows without positive numeric half-life: 277.
- Excluded rows with invalid A/Z/N/P: 1.
- Retrospective grouped cross-validation on NUBASE2020, not a prospective prediction of nuclides unknown when the model was designed.
- P is computed from mass and box position; this tests whether it improves out-of-element prediction over A/Z/parity, not whether P is physically independent of mass.
- A small change in MAE is not evidence of a new physical mechanism. Large multiplicative error factors indicate weak half-life prediction even if one feature set ranks better.
- This is a separate fixed-protocol evaluation on the wider eligible dataset; do not pool it with the earlier six-element exploratory result.

## Aggregate result values
- Records predicted exactly once: 2272.
- Held-out element folds: 110.
- Eligible elements with one or more records: 110.
