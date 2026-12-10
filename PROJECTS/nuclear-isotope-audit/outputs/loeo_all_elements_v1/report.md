# Full-table leave-one-element-out validation: P vs A (NUBASE2020)

## Frozen protocol
- Input: PROJECTS/nuclear-isotope-audit/outputs/nubase2020_v3_1_published/nubase_ground_states_v3_1.csv; ground-state records in source: 3558.
- Eligible isotope records: 2247 across 110 elements.
- Eligibility: State_Type=GROUND, Mass_Status=REPORTED_UNFLAGGED, Half_Life_Status=NUMERIC_REPORTED with positive Half_Life_Seconds, valid A/Z/N/P.
- Target: log10(Half_Life_Seconds).
- Each element is held out in turn; all its eligible isotopes are predicted without training on that element.
- Feature standardization is fitted on training data only.
- Ridge regression with fixed alpha=1.0; no hyperparameter tuning, feature selection, or threshold selection on held-out folds.
- N parity is coded as 0 for even N and 1 for odd N.

## Aggregate held-out performance (micro-averaged MAE)

| Model | Features | MAE (dex) | Approx. multiplicative error factor |
|---|---|---:|---:|
| Training mean | none | 2.686074 | 485 |
| A/Z/parity | A, Z, parity(N) | 2.616864 | 414 |
| P/Z/parity | P, Z, parity(N) | 2.615066 | 412 |
| A/Z/parity/P | A, Z, parity(N), P | 2.628820 | 425 |

## Fold-level results

| Held-out element | n | MAE mean | MAE A/Z/parity | MAE P/Z/parity | MAE A/Z/parity/P |
|---|---:|---:|---:|---:|---:|
| Ac | 32 | 2.7571 | 3.4618 | 3.4287 | 3.4340 |
| Ag | 28 | 1.4939 | 1.6689 | 1.5163 | 1.6625 |
| Al | 14 | 2.9057 | 2.1690 | 2.0968 | 2.1881 |
| Am | 10 | 3.5819 | 2.3365 | 2.5976 | 2.4098 |
| Ar | 14 | 2.7158 | 2.6599 | 2.6488 | 2.5608 |
| As | 22 | 1.9677 | 2.1881 | 2.0978 | 2.1437 |
| At | 34 | 2.2861 | 2.8049 | 2.7863 | 2.7999 |
| Au | 31 | 1.9852 | 1.8472 | 2.0121 | 1.8575 |
| B | 9 | 7.6666 | 5.9188 | 5.7393 | 5.8708 |
| Ba | 27 | 1.7816 | 1.8446 | 1.8459 | 1.9749 |
| Be | 10 | 13.4513 | 12.6407 | 12.5079 | 12.5791 |
| Bh | 2 | 3.3851 | 5.3321 | 5.1761 | 5.1223 |
| Bi | 32 | 2.0523 | 1.8407 | 1.9254 | 1.8455 |
| Bk | 8 | 3.7374 | 2.0202 | 2.3506 | 2.1242 |
| Br | 22 | 1.5158 | 1.8395 | 1.6967 | 1.7742 |
| C | 12 | 4.7120 | 3.7921 | 3.7239 | 3.8054 |
| Ca | 15 | 3.0413 | 2.5370 | 2.5673 | 2.5512 |
| Cd | 28 | 1.7755 | 1.8796 | 1.6863 | 1.8458 |
| Ce | 22 | 1.8573 | 1.9202 | 1.8842 | 2.0539 |
| Cf | 14 | 3.9369 | 2.8973 | 3.1045 | 2.9456 |
| Cl | 14 | 2.2987 | 1.8990 | 1.8517 | 1.8483 |
| Cm | 16 | 4.9756 | 3.8926 | 4.0865 | 3.9547 |
| Co | 21 | 2.9029 | 2.6065 | 2.5800 | 2.5983 |
| Cr | 17 | 2.2431 | 1.8462 | 1.8091 | 1.8196 |
| Cs | 33 | 2.3165 | 2.3564 | 2.4528 | 2.5790 |
| Cu | 23 | 1.6509 | 1.5408 | 1.5845 | 1.6905 |
| Db | 3 | 1.7650 | 3.6636 | 3.4790 | 3.4703 |
| Ds | 2 | 5.5661 | 7.6513 | 7.4692 | 7.4205 |
| Dy | 20 | 2.0371 | 1.8610 | 1.8601 | 1.8024 |
| Er | 21 | 1.6401 | 1.4394 | 1.5266 | 1.4070 |
| Es | 7 | 3.5325 | 2.3103 | 2.5415 | 2.3808 |
| Eu | 25 | 2.7641 | 2.7260 | 2.7130 | 2.6869 |
| F | 15 | 7.6309 | 6.6408 | 6.5579 | 6.5913 |
| Fe | 16 | 2.9710 | 2.8170 | 2.8246 | 2.8178 |
| Fm | 11 | 2.2545 | 1.4101 | 1.5731 | 1.4575 |
| Fr | 36 | 2.0972 | 3.1281 | 2.9943 | 3.0986 |
| Ga | 23 | 1.7442 | 1.8232 | 1.7615 | 1.8863 |
| Gd | 22 | 3.3153 | 3.3182 | 3.2448 | 3.2981 |
| Ge | 19 | 1.9517 | 2.1431 | 2.0817 | 2.2227 |
| H | 4 | 19.4743 | 18.6019 | 18.4724 | 18.5807 |
| He | 6 | 16.1115 | 14.4008 | 14.2096 | 14.4422 |
| Hf | 24 | 2.1796 | 1.9906 | 2.1228 | 2.0044 |
| Hg | 29 | 2.0610 | 2.1124 | 2.2707 | 2.1374 |
| Ho | 27 | 1.4166 | 1.2410 | 1.3189 | 1.2373 |
| Hs | 3 | 3.6980 | 5.7124 | 5.5293 | 5.4994 |
| I | 33 | 2.3350 | 2.3645 | 2.4758 | 2.5112 |
| In | 32 | 1.9698 | 2.0789 | 1.8905 | 2.0421 |
| Ir | 29 | 1.8357 | 1.7568 | 1.9015 | 1.7743 |
| K | 17 | 2.6375 | 2.5340 | 2.5047 | 2.5194 |
| Kr | 21 | 2.4481 | 2.6231 | 2.4535 | 2.5741 |
| La | 27 | 2.2523 | 2.3508 | 2.3737 | 2.5873 |
| Li | 7 | 14.4481 | 12.7287 | 12.5669 | 12.7394 |
| Lr | 4 | 0.9450 | 2.8116 | 2.5987 | 2.6344 |
| Lu | 28 | 2.3527 | 2.1335 | 2.2433 | 2.1367 |
| Md | 7 | 1.4109 | 1.5570 | 1.4933 | 1.4876 |
| Mg | 16 | 3.3223 | 2.2992 | 2.1989 | 2.2915 |
| Mn | 20 | 3.0223 | 2.5577 | 2.5039 | 2.5038 |
| Mo | 20 | 1.6829 | 1.7818 | 1.6735 | 1.7591 |
| Mt | 1 | 4.5989 | 6.6329 | 6.4751 | 6.4013 |
| N | 12 | 5.9786 | 4.7480 | 4.7812 | 4.9040 |
| Na | 15 | 4.3032 | 3.5103 | 3.3459 | 3.4197 |
| Nb | 27 | 2.7442 | 2.7721 | 2.6127 | 2.7476 |
| Nd | 24 | 1.4402 | 1.5463 | 1.4531 | 1.6277 |
| Ne | 13 | 4.0839 | 3.0852 | 2.9339 | 2.9811 |
| Ni | 17 | 2.9752 | 2.8133 | 2.9496 | 2.9968 |
| No | 7 | 0.8263 | 2.1310 | 1.8396 | 1.9608 |
| Np | 21 | 4.3761 | 4.3062 | 4.3653 | 4.2807 |
| O | 13 | 7.3654 | 6.5700 | 6.5444 | 6.5704 |
| Os | 26 | 2.5021 | 2.2862 | 2.4850 | 2.3059 |
| P | 15 | 2.1522 | 1.6287 | 1.6513 | 1.7417 |
| Pa | 28 | 3.7381 | 4.0578 | 4.0851 | 4.0305 |
| Pb | 33 | 2.5881 | 2.3837 | 2.5605 | 2.3925 |
| Pd | 26 | 2.1176 | 2.2005 | 2.0982 | 2.1840 |
| Pm | 28 | 2.0550 | 2.0714 | 2.0012 | 2.0578 |
| Po | 36 | 3.0502 | 3.2926 | 3.3270 | 3.2947 |
| Pr | 29 | 1.2604 | 1.3190 | 1.2591 | 1.4158 |
| Pt | 29 | 2.6600 | 2.4930 | 2.6794 | 2.5064 |
| Pu | 19 | 4.6297 | 3.6029 | 3.8011 | 3.6498 |
| Ra | 34 | 2.8640 | 3.5056 | 3.5164 | 3.4829 |
| Rb | 28 | 2.4883 | 2.6466 | 2.4589 | 2.6067 |
| Re | 28 | 2.3155 | 2.1232 | 2.2746 | 2.1397 |
| Rf | 4 | 2.6682 | 4.6100 | 4.3686 | 4.4283 |
| Rh | 28 | 1.8274 | 1.9180 | 1.7477 | 1.8917 |
| Rn | 37 | 2.3848 | 2.8407 | 2.8309 | 2.8294 |
| Ru | 22 | 1.8601 | 1.8993 | 1.7971 | 1.8795 |
| S | 13 | 2.0851 | 1.4563 | 1.4179 | 1.4131 |
| Sb | 31 | 1.8197 | 1.8578 | 1.9439 | 1.9467 |
| Sc | 18 | 2.4546 | 2.2909 | 2.2400 | 2.2724 |
| Se | 19 | 2.2317 | 2.4500 | 2.3186 | 2.4200 |
| Sg | 3 | 3.5793 | 5.5390 | 5.3396 | 5.3414 |
| Si | 14 | 2.6697 | 1.7159 | 1.7866 | 1.9045 |
| Sm | 24 | 2.7666 | 2.7778 | 2.6642 | 2.7234 |
| Sn | 25 | 2.0370 | 2.1096 | 2.1497 | 2.1656 |
| Sr | 24 | 2.3347 | 2.4948 | 2.3865 | 2.4553 |
| Ta | 27 | 1.8737 | 1.6076 | 1.7322 | 1.5964 |
| Tb | 27 | 2.3488 | 2.2406 | 2.2272 | 2.2105 |
| Tc | 28 | 2.5776 | 2.6628 | 2.5566 | 2.6454 |
| Te | 27 | 2.0490 | 2.0801 | 2.1120 | 2.1638 |
| Th | 29 | 4.4014 | 4.6363 | 4.6700 | 4.6089 |
| Ti | 15 | 2.4817 | 2.0021 | 1.9715 | 1.9870 |
| Tl | 32 | 1.6473 | 1.6745 | 1.7655 | 1.6876 |
| Tm | 27 | 1.8823 | 1.6517 | 1.7357 | 1.6283 |
| U | 24 | 5.9572 | 5.8004 | 5.9065 | 5.7985 |
| V | 19 | 2.4649 | 2.0354 | 1.9625 | 1.9979 |
| W | 24 | 1.8347 | 1.5874 | 1.7457 | 1.5853 |
| Xe | 29 | 1.9410 | 1.9518 | 2.0340 | 2.1273 |
| Y | 24 | 2.0228 | 2.2273 | 2.0723 | 2.1894 |
| Yb | 20 | 1.5126 | 1.2865 | 1.4023 | 1.2636 |
| Zn | 20 | 1.7915 | 1.8316 | 1.7945 | 1.9300 |
| Zr | 20 | 2.4305 | 2.5894 | 2.4224 | 2.5568 |

## Exclusions and interpretation
- Excluded non-ground-state rows: 0.
- Excluded ground-state rows without REPORTED_UNFLAGGED mass: 1008.
- Excluded rows without positive numeric half-life: 302.
- Excluded rows with invalid A/Z/N/P: 1.
- Retrospective grouped cross-validation on NUBASE2020, not a prospective prediction of nuclides unknown when the model was designed.
- P is computed from mass and box position; this tests whether it improves out-of-element prediction over A/Z/parity, not whether P is physically independent of mass.
- A small change in MAE is not evidence of a new physical mechanism. Large multiplicative error factors indicate weak half-life prediction even if one feature set ranks better.
- This is a separate fixed-protocol evaluation on the wider eligible dataset; do not pool it with the earlier six-element exploratory result.

## Aggregate result values
- Records predicted exactly once: 2247.
- Held-out element folds: 110.
- Eligible elements with one or more records: 110.
