# =========================================================
# نموذج الصندوق الثنائي - الإصدار 6.1.1
# The Binary Box Model - Corrected Verification Version
# =========================================================

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

b = 0.01691  # ثابت النموذج - محفوظ دون تغيير

# قاعدة البيانات:
# (Z, Symbol, A, M, Isotope, Stability, Mass_Type,
#  Mass_Unc, Mass_Src, Stab_Src, HL, HL_Unc, HL_Src,
#  Sel_Reason)

isotopes_data = [
    (1, 'H', 1, 1.007825, 'H-1', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (2, 'He', 4, 4.002603, 'He-4', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (3, 'Li', 7, 7.016004, 'Li-7', 'Stable', 'Experimental', 3e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (4, 'Be', 9, 9.012182, 'Be-9', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (5, 'B', 11, 11.009305, 'B-11', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (6, 'C', 12, 12.000000, 'C-12', 'Stable', 'Experimental', 0.0, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Defining standard'),
    (7, 'N', 14, 14.003074, 'N-14', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (8, 'O', 16, 15.994915, 'O-16', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (9, 'F', 19, 18.998403, 'F-19', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (10, 'Ne', 20, 19.992440, 'Ne-20', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (11, 'Na', 23, 22.989770, 'Na-23', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (12, 'Mg', 24, 23.985042, 'Mg-24', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (13, 'Al', 27, 26.981538, 'Al-27', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (14, 'Si', 28, 27.976927, 'Si-28', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (15, 'P', 31, 30.973762, 'P-31', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (16, 'S', 32, 31.972071, 'S-32', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (17, 'Cl', 35, 34.968853, 'Cl-35', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (18, 'Ar', 40, 39.962383, 'Ar-40', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (19, 'K', 39, 38.963707, 'K-39', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (20, 'Ca', 40, 39.962591, 'Ca-40', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (21, 'Sc', 45, 44.955910, 'Sc-45', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (22, 'Ti', 48, 47.947947, 'Ti-48', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (23, 'V', 51, 50.943964, 'V-51', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (24, 'Cr', 52, 51.940512, 'Cr-52', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (25, 'Mn', 55, 54.938050, 'Mn-55', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (26, 'Fe', 56, 55.934942, 'Fe-56', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (27, 'Co', 59, 58.933200, 'Co-59', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (28, 'Ni', 58, 57.935348, 'Ni-58', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (29, 'Cu', 63, 62.929601, 'Cu-63', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (30, 'Zn', 64, 63.929147, 'Zn-64', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (31, 'Ga', 69, 68.925581, 'Ga-69', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (32, 'Ge', 74, 73.921178, 'Ge-74', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (33, 'As', 75, 74.921596, 'As-75', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (34, 'Se', 80, 79.916522, 'Se-80', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (35, 'Br', 79, 78.918338, 'Br-79', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (36, 'Kr', 84, 83.911507, 'Kr-84', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (37, 'Rb', 85, 84.911789, 'Rb-85', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (38, 'Sr', 88, 87.905614, 'Sr-88', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (39, 'Y', 89, 88.905848, 'Y-89', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (40, 'Zr', 90, 89.904704, 'Zr-90', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (41, 'Nb', 93, 92.906378, 'Nb-93', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (42, 'Mo', 98, 97.905408, 'Mo-98', 'Stable', 'Experimental', 1e-8, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (43, 'Tc', 98, 97.907216, 'Tc-98', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '4.2e6 y', '± 0.1e6 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (44, 'Ru', 102, 101.904349, 'Ru-102', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (45, 'Rh', 103, 102.905504, 'Rh-103', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (46, 'Pd', 106, 105.903483, 'Pd-106', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (47, 'Ag', 107, 106.905093, 'Ag-107', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (48, 'Cd', 114, 113.903358, 'Cd-114', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (49, 'In', 115, 114.903878, 'In-115', 'Radioactive', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', '4.4e14 y', '± 0.1e14 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (50, 'Sn', 120, 119.902197, 'Sn-120', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (51, 'Sb', 121, 120.903818, 'Sb-121', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (52, 'Te', 130, 129.906223, 'Te-130', 'Radioactive', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', '7.9e20 y', '± 0.1e20 y', 'NUBASE2020', 'Longest-lived (Double Beta Decay)'),
    (53, 'I', 127, 126.904468, 'I-127', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (54, 'Xe', 132, 131.904154, 'Xe-132', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (55, 'Cs', 133, 132.905447, 'Cs-133', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (56, 'Ba', 138, 137.905241, 'Ba-138', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (57, 'La', 139, 138.906348, 'La-139', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (58, 'Ce', 140, 139.905434, 'Ce-140', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (59, 'Pr', 141, 140.907648, 'Pr-141', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (60, 'Nd', 142, 141.907719, 'Nd-142', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (61, 'Pm', 145, 144.912744, 'Pm-145', 'Radioactive', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', '17.7 y', '± 0.1 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (62, 'Sm', 152, 151.919728, 'Sm-152', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (63, 'Eu', 153, 152.921226, 'Eu-153', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (64, 'Gd', 158, 157.924101, 'Gd-158', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (65, 'Tb', 159, 158.925343, 'Tb-159', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (66, 'Dy', 164, 163.929171, 'Dy-164', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (67, 'Ho', 165, 164.930319, 'Ho-165', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (68, 'Er', 166, 165.930290, 'Er-166', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (69, 'Tm', 169, 168.934211, 'Tm-169', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (70, 'Yb', 174, 173.938858, 'Yb-174', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (71, 'Lu', 175, 174.940768, 'Lu-175', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (72, 'Hf', 180, 179.946549, 'Hf-180', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (73, 'Ta', 181, 180.947996, 'Ta-181', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (74, 'W', 184, 183.950933, 'W-184', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (75, 'Re', 187, 186.955751, 'Re-187', 'Radioactive', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', '4.1e10 y', '± 0.1e10 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (76, 'Os', 192, 191.961479, 'Os-192', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (77, 'Ir', 193, 192.962924, 'Ir-193', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (78, 'Pt', 195, 194.964774, 'Pt-195', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (79, 'Au', 197, 196.966552, 'Au-197', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Only stable isotope'),
    (80, 'Hg', 202, 201.970626, 'Hg-202', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (81, 'Tl', 205, 204.974412, 'Tl-205', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (82, 'Pb', 208, 207.976636, 'Pb-208', 'Stable', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', 'Stable', 'N/A', 'NUBASE2020', 'Most abundant'),
    (83, 'Bi', 209, 208.980384, 'Bi-209', 'Radioactive', 'Experimental', 1e-7, 'AME2020', 'NUBASE2020', '2.01e19 y', '± 0.08e19 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (84, 'Po', 209, 208.982404, 'Po-209', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '125 y', '± 1 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (85, 'At', 210, 209.987147, 'At-210', 'Radioactive', 'Estimated', 4e-6, 'AME2020', 'NUBASE2020', '8.1 h', '± 0.4 h', 'NUBASE2020', 'Longest-lived among measured/estimated'),
    (86, 'Rn', 222, 222.017578, 'Rn-222', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '3.8 d', '± 0.1 d', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (87, 'Fr', 223, 223.019736, 'Fr-223', 'Radioactive', 'Experimental', 4e-6, 'AME2020', 'NUBASE2020', '22 m', '± 1 m', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (88, 'Ra', 226, 226.025410, 'Ra-226', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '1600 y', '± 10 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (89, 'Ac', 227, 227.027747, 'Ac-227', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '21.7 y', '± 0.1 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (90, 'Th', 232, 232.038051, 'Th-232', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '1.4e10 y', '± 0.1e10 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (91, 'Pa', 231, 231.035880, 'Pa-231', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '3.2e4 y', '± 0.1e4 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (92, 'U', 238, 238.050782, 'U-238', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '4.46e9 y', '± 0.03e9 y', 'NUBASE2020', 'Most abundant'),
    (93, 'Np', 237, 237.048167, 'Np-237', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '2.14e6 y', '± 0.01e6 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (94, 'Pu', 244, 244.064198, 'Pu-244', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '8.0e7 y', '± 0.1e7 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (95, 'Am', 243, 243.061372, 'Am-243', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '7370 y', '± 10 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (96, 'Cm', 247, 247.070347, 'Cm-247', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '1.56e7 y', '± 0.01e7 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (97, 'Bk', 247, 247.070299, 'Bk-247', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '1380 y', '± 10 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (98, 'Cf', 251, 251.079580, 'Cf-251', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '898 y', '± 2 y', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (99, 'Es', 252, 252.082970, 'Es-252', 'Radioactive', 'Estimated', 1e-5, 'AME2020', 'NUBASE2020', '472 d', '± 2 d', 'NUBASE2020', 'Longest-lived (estimated)'),
    (100, 'Fm', 257, 257.095099, 'Fm-257', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '100.5 d', '± 0.1 d', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (101, 'Md', 258, 258.098425, 'Md-258', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '51.5 d', '± 0.1 d', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (102, 'No', 259, 259.101020, 'No-259', 'Radioactive', 'Experimental', 3e-6, 'AME2020', 'NUBASE2020', '58 m', '± 1 m', 'NUBASE2020', 'Longest-lived among measured isotopes'),
    (103, 'Lr', 266, 266.119830, 'Lr-266', 'Radioactive', 'Estimated', 2e-5, 'AME2020', 'NUBASE2020', '11 h', '± 1 h', 'NUBASE2020', 'Longest-lived among measured/estimated'),
    (104, 'Rf', 267, 267.121790, 'Rf-267', 'Radioactive', 'Estimated', 2e-5, 'AME2020', 'NUBASE2020', '1.3 h', '± 0.1 h', 'NUBASE2020', 'Longest-lived (estimated)'),
    (105, 'Db', 268, 268.125670, 'Db-268', 'Radioactive', 'Estimated', 2e-5, 'AME2020', 'NUBASE2020', '28 h', '± 1 h', 'NUBASE2020', 'Longest-lived (estimated)'),
    (106, 'Sg', 269, 269.128700, 'Sg-269', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '14 min', '± 1 min', 'NUBASE2020', 'Longest-lived (estimated)'),
    (107, 'Bh', 270, 270.133300, 'Bh-270', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '1 min', '± 0.1 min', 'NUBASE2020', 'Longest-lived (estimated)'),
    (108, 'Hs', 269, 269.132700, 'Hs-269', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '16 s', '± 1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (109, 'Mt', 276, 276.151590, 'Mt-276', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '0.6 s', '± 0.1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (110, 'Ds', 281, 281.164510, 'Ds-281', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '14 s', '± 3 s', 'NUBASE2020', 'Longest-lived (measured/estimated)'),
    (111, 'Rg', 280, 280.164470, 'Rg-280', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '4.6 s', '± 0.1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (112, 'Cn', 285, 285.177120, 'Cn-285', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '28 s', '± 1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (113, 'Nh', 284, 284.178730, 'Nh-284', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '1.6 s', '± 0.1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (114, 'Fl', 289, 289.190420, 'Fl-289', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '2.6 s', '± 0.1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (115, 'Mc', 288, 288.192490, 'Mc-288', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '0.2 s', '± 0.1 s', 'NUBASE2020', 'Longest-lived (estimated)'),
    (116, 'Lv', 293, 293.204490, 'Lv-293', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '53 ms', '± 5 ms', 'NUBASE2020', 'Longest-lived (estimated)'),
    (117, 'Ts', 294, 294.210460, 'Ts-294', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '51 ms', '± 5 ms', 'NUBASE2020', 'Longest-lived (estimated)'),
    (118, 'Og', 294, 294.213920, 'Og-294', 'Radioactive', 'Estimated', 3e-5, 'AME2020', 'NUBASE2020', '0.7 ms', '± 0.1 ms', 'NUBASE2020', 'Longest-lived (estimated)')
]


# =========================================================
# 2. استخراج المتجهات من قاعدة البيانات
# =========================================================

Z = np.array([x[0] for x in isotopes_data], dtype=int)
Symbols = [x[1] for x in isotopes_data]
A = np.array([x[2] for x in isotopes_data], dtype=int)
M = np.array([x[3] for x in isotopes_data], dtype=float)

Isotope_Names = [x[4] for x in isotopes_data]
Stability_Status = [x[5] for x in isotopes_data]
Mass_Type = [x[6] for x in isotopes_data]
Mass_Uncertainty = [x[7] for x in isotopes_data]
Mass_Source = [x[8] for x in isotopes_data]
Stability_Source = [x[9] for x in isotopes_data]
Half_Life = [x[10] for x in isotopes_data]
Half_Life_Uncertainty = [x[11] for x in isotopes_data]
HL_Source = [x[12] for x in isotopes_data]
Selection_Reason = [x[13] for x in isotopes_data]


# =========================================================
# 3. الحسابات الرياضية - دون تغيير معادلات النموذج
# =========================================================

N = A - Z
P_pi = np.where(N % 2 == 0, 1, -1)
n = np.floor(np.log2(M / b) + 1e-9).astype(int)
L = b * 2.0**n
U = 2 * L
P = (M - L) / L * 100
P_comp = (Z / A) * 100

# P_Z: أقرب عدد سحري مع اختيار الأصغر عند التعادل
magic_protons = [2, 8, 20, 28, 50, 82]
Z_magic_list = []
for z in Z:
    distances = [abs(z - m) for m in magic_protons]
    min_dist = min(distances)
    candidates = [m for m in magic_protons if abs(z - m) == min_dist]
    Z_magic_list.append(min(candidates))
Z_magic = np.array(Z_magic_list)
P_Z = ((Z - Z_magic) / Z_magic) * 100

# C_Z: المؤشر الكتلي التراكمي
C_Z = np.zeros(len(Z))
sum_U_minus_M = 0.0
sum_M = 0.0
for i in range(len(Z)):
    sum_U_minus_M += (U[i] - M[i])
    sum_M += M[i]
    C_Z[i] = (sum_U_minus_M / sum_M) * 100


# =========================================================
# 4. سجل التحقق البرمجي
# =========================================================

print("=========================================")
print("       VERIFICATION LOG (v6.1.1)         ")
print("=========================================")

all_tests_passed = True

def record_test(condition, success_message, failure_message):
    global all_tests_passed
    if condition:
        print("PASS:", success_message)
    else:
        print("FAIL:", failure_message)
        all_tests_passed = False

# الاختبار 1: عدد العناصر
record_test(
    len(Z) == 118,
    "118 elements found.",
    f"Expected 118 elements, found {len(Z)}."
)

# الاختبار 2: تسلسل Z من 1 إلى 118
record_test(
    np.array_equal(Z, np.arange(1, 119)),
    "Z values are exactly 1 through 118.",
    "Z values are missing, duplicated, or out of order."
)

# الاختبار 3: تفرد الرموز
record_test(
    len(set(Symbols)) == len(Symbols),
    "No duplicate element symbols.",
    "Duplicate element symbols found."
)

# الاختبار 4: تطابق اسم النظير مع A
name_mismatch = False
for isotope, a_value in zip(Isotope_Names, A):
    try:
        isotope_a = int(isotope.rsplit("-", 1)[1])
        if isotope_a != int(a_value):
            name_mismatch = True
            break
    except (ValueError, IndexError, TypeError):
        name_mismatch = True
        break
record_test(
    not name_mismatch,
    "Isotope names match A values.",
    "Isotope name and mass number mismatch."
)

# الاختبار 5: صلاحية العدد الكتلي
# ملاحظة: هذا هو الشرط كما ورد في النص المستلم؛ H-1 يحقق A = Z.
record_test(
    np.all(np.isfinite(A))
    and np.all(A >= Z)
    and np.all(A == np.floor(A)),
    "A values are valid integers greater than or equal to Z.",
    "Invalid A values."
)

# الاختبار 6: صلاحية الكتل الذرية
record_test(
    np.all(np.isfinite(M)) and np.all(M > 0),
    "All atomic masses are positive and finite.",
    "Invalid atomic mass values."
)

# الاختبار 7: حدود الصناديق
record_test(
    np.all(M >= L) and np.all(M < U),
    "L <= M < U holds for all elements.",
    "One or more masses are outside their box boundaries."
)

# الاختبار 8: عدم يقين الكتل
mass_unc = np.asarray(Mass_Uncertainty, dtype=float)
record_test(
    np.all(np.isfinite(mass_unc))
    and np.all(mass_unc >= 0),
    "Mass uncertainties are finite and non-negative.",
    "Invalid mass uncertainty values."
)

# الاختبار 9: اتساق N مع تعريفه
# هذا اختبار اتساق داخلي وليس تحققاً مستقلاً من مصدر نووي.
record_test(
    np.array_equal(N, A - Z),
    "N is internally consistent with A - Z.",
    "N calculation inconsistency."
)

# الاختبار 10: اتساق حالة الاستقرار وعمر النصف
stability_mismatch = False
for status, half_life in zip(Stability_Status, Half_Life):
    if status == "Stable" and half_life != "Stable":
        stability_mismatch = True
        break
    if status == "Radioactive" and half_life == "Stable":
        stability_mismatch = True
        break
record_test(
    not stability_mismatch,
    "Stability status is consistent with half-life labels.",
    "Stability status and half-life labels conflict."
)

# الاختبار 11: أطوال الأعمدة
columns_lengths = [
    len(Z), len(Symbols), len(A), len(M), len(Isotope_Names),
    len(Stability_Status), len(Mass_Type), len(Mass_Uncertainty),
    len(Mass_Source), len(Stability_Source), len(Half_Life),
    len(Half_Life_Uncertainty), len(HL_Source), len(Selection_Reason)
]
record_test(
    len(set(columns_lengths)) == 1 and columns_lengths[0] == 118,
    "All data columns have equal length (118).",
    "Data columns have inconsistent lengths."
)

# الاختبار 12: اكتمال البيانات الوصفية
metadata_columns = [
    Mass_Type, Mass_Source, Stability_Source,
    Half_Life, HL_Source, Selection_Reason
]
metadata_valid = all(
    len(column) == 118
    and all(isinstance(value, str) and value.strip() != "" for value in column)
    for column in metadata_columns
)
record_test(
    metadata_valid,
    "Required metadata fields are populated.",
    "Missing or invalid metadata fields."
)

# إيقاف التنفيذ إذا فشل أي اختبار
if not all_tests_passed:
    raise RuntimeError(
        "Verification failed. CSV export and plotting stopped."
    )
print("\nALL PROGRAMMATIC CHECKS PASSED.")


# =========================================================
# 5. عرض بعض النتائج المرجعية
# =========================================================

idx_fe = np.where(Z == 26)[0][0]
idx_pb = np.where(Z == 82)[0][0]
idx_u = np.where(Z == 92)[0][0]
idx_tc = np.where(Z == 43)[0][0]
idx_te = np.where(Z == 52)[0][0]
idx_ds = np.where(Z == 110)[0][0]

print("\n--- C_Z VALUES ---")
print(f"Fe (Z=26): {C_Z[idx_fe]:.4f}%")
print(f"Pb (Z=82): {C_Z[idx_pb]:.4f}%")
print(f"U  (Z=92): {C_Z[idx_u]:.4f}%")

print("\n--- SELECTED ISOTOPES ---")
print(f"Tc: {Isotope_Names[idx_tc]} | HL: {Half_Life[idx_tc]}")
print(f"Te: {Isotope_Names[idx_te]} | HL: {Half_Life[idx_te]}")
print(f"Ds: {Isotope_Names[idx_ds]} | HL: {Half_Life[idx_ds]}")


# =========================================================
# 6. تصدير البيانات بعد نجاح الاختبارات
# =========================================================

df = pd.DataFrame({
    'Z': Z,
    'Symbol': Symbols,
    'Isotope': Isotope_Names,
    'A': A,
    'M': M,
    'N': N,
    'Box(n)': n,
    'L': L,
    'U': U,
    'P(%)': P,
    'P_comp(%)': P_comp,
    'Z_magic': Z_magic,
    'P_Z(%)': P_Z,
    'P_pi': P_pi,
    'C_Z(%)': C_Z,
    'Stability_Status': Stability_Status,
    'Mass_Type': Mass_Type,
    'Mass_Uncertainty': Mass_Uncertainty,
    'Mass_Source': Mass_Source,
    'Stability_Source': Stability_Source,
    'Half_Life': Half_Life,
    'Half_Life_Uncertainty': Half_Life_Uncertainty,
    'HL_Source': HL_Source,
    'Selection_Reason': Selection_Reason
})
df.to_csv('binary_box_data_v6_1_1.csv', index=False)
print("\nCSV exported successfully:")
print("binary_box_data_v6_1_1.csv")


# =========================================================
# 7. الرسم الأول: موقع العناصر داخل الصناديق
# P مقابل Z
# =========================================================

plt.figure(figsize=(14, 6))
scatter = plt.scatter(
    Z, P, c=n, cmap='viridis', s=45,
    edgecolors='black', linewidths=0.4
)
plt.axhline(50, color='red', linestyle='--', linewidth=1.5, label='P = 50%')
plt.xlabel('Atomic Number (Z)')
plt.ylabel('Position inside Box P (%)')
plt.title('Binary Box Model - Element Positions')
plt.colorbar(scatter, label='Box Number (n)')
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()
plt.savefig('01_binary_box_positions.png', dpi=300, bbox_inches='tight')
plt.show()


# =========================================================
# 8. الرسم الثاني: خريطة الصناديق والزوجية النووية
# =========================================================

plt.figure(figsize=(14, 7))
even_mask = (N % 2 == 0)
odd_mask = (N % 2 != 0)
plt.scatter(
    Z[even_mask], n[even_mask], marker='o', s=55,
    c=P[even_mask], cmap='plasma', edgecolors='black',
    linewidths=0.4, label='Even N'
)
plt.scatter(
    Z[odd_mask], n[odd_mask], marker='X', s=65,
    c=P[odd_mask], cmap='plasma', edgecolors='black',
    linewidths=0.4, label='Odd N'
)
plt.xlabel('Atomic Number (Z)')
plt.ylabel('Box Number (n)')
plt.title('Binary Box Map - Neutron Parity')
plt.colorbar(label='P (%)')
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()
plt.savefig('02_binary_box_map.png', dpi=300, bbox_inches='tight')
plt.show()


# =========================================================
# 9. الرسم الثالث: موضع نظير الرصاص المختار Pb-208
# =========================================================

pb_idx = np.where(Z == 82)[0][0]
plt.figure(figsize=(9, 6))
plt.scatter(
    [A[pb_idx]], [P[pb_idx]], s=180,
    color='darkred', edgecolors='black',
    linewidths=1.0, label='Pb-208'
)
plt.annotate(
    f"Pb-208\nM = {M[pb_idx]:.6f} u\nP = {P[pb_idx]:.3f}%",
    (A[pb_idx], P[pb_idx]), xytext=(15, 15),
    textcoords='offset points', fontsize=10,
    arrowprops=dict(arrowstyle='->')
)
plt.axhline(50, color='gray', linestyle='--', linewidth=1, label='P = 50%')
plt.xlabel('Mass Number (A)')
plt.ylabel('Position inside Box P (%)')
plt.title('Lead Selected Isotope - Pb-208')
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig('03_lead_208_position.png', dpi=300, bbox_inches='tight')
plt.show()


# =========================================================
# 10. الرسم الرابع: خريطة المؤشرات P و P_comp
# حجم الفقاعة يتبع البعد عن 40% في P_comp
# =========================================================

bubble_sizes = 30 + 10 * np.abs(P_comp - 40)
plt.figure(figsize=(14, 7))
bubble = plt.scatter(
    Z, P_comp, s=bubble_sizes, c=P,
    cmap='coolwarm', alpha=0.75,
    edgecolors='black', linewidths=0.4
)
plt.axhline(
    40, color='black', linestyle='--',
    linewidth=1.2, label='P_comp = 40% reference'
)
plt.xlabel('Atomic Number (Z)')
plt.ylabel('P_comp = 100 × Z/A (%)')
plt.title('Binary Box Model - Composition and Box Position')
plt.colorbar(bubble, label='P (%)')
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()
plt.savefig('04_composition_bubble_map.png', dpi=300, bbox_inches='tight')
plt.show()


# =========================================================
# 11. حفظ الرسوم والنتائج
# =========================================================

print("\n=========================================")
print("       BINARY BOX MODEL v6.1.1")
print("=========================================")
print("Elements processed:", len(Z))
print("Constant b:", b)
print("\nFiles created:")
print("1. binary_box_data_v6_1_1.csv")
print("2. 01_binary_box_positions.png")
print("3. 02_binary_box_map.png")
print("4. 03_lead_208_position.png")
print("5. 04_composition_bubble_map.png")
print("\nExecution completed.")
print("=========================================")
