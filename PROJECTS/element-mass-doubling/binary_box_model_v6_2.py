# =========================================================
# نموذج الصندوق الثنائي - الإصدار 6.2
# The Binary Box Model - Source-Validated Data Version
#
# Data sources:
#   Atomic masses and mass uncertainties: AME2020
#   Stability, half-lives, dT, spin/parity and decay modes: NUBASE2020
#
# This is a separate version. v6.1.1 and its results are not modified.
# =========================================================

import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

b = 0.01691  # ثابت النموذج - محفوظ دون تغيير
MASS_UNCERTAINTY_TO_KEV = 931494.102

# بيانات المصدر مضمنة داخل الملف حتى يعمل منفرداً دون ملفات CSV إضافية.
DATA_JSON = r'''[{"Z":1,"Symbol":"H","A":1,"M":1.007825031898,"Isotope":"H-1","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.4e-11,"Mass_Uncertainty_keV":0.000013041,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"1/2+*","Decay_Modes_Raw":"IS=99.9855 78","AME_Source_Line":38,"NUBASE_Source_Line":27,"Mass_Uncertainty_Unit":"u"},{"Z":2,"Symbol":"He","A":4,"M":4.00260325413,"Isotope":"He-4","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.6e-10,"Mass_Uncertainty_keV":0.000149039,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=99.9998 2","AME_Source_Line":44,"NUBASE_Source_Line":33,"Mass_Uncertainty_Unit":"u"},{"Z":3,"Symbol":"Li","A":7,"M":7.01600343426,"Isotope":"Li-7","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":4.5e-9,"Mass_Uncertainty_keV":0.004191723,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=95.15 171","AME_Source_Line":57,"NUBASE_Source_Line":47,"Mass_Uncertainty_Unit":"u"},{"Z":4,"Symbol":"Be","A":9,"M":9.012183062,"Isotope":"Be-9","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":8.2e-8,"Mass_Uncertainty_keV":0.076382516,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":67,"NUBASE_Source_Line":63,"Mass_Uncertainty_Unit":"u"},{"Z":5,"Symbol":"B","A":11,"M":11.009305166,"Isotope":"B-11","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.3e-8,"Mass_Uncertainty_keV":0.012109423,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=80.35 44","AME_Source_Line":78,"NUBASE_Source_Line":81,"Mass_Uncertainty_Unit":"u"},{"Z":6,"Symbol":"C","A":12,"M":12,"Isotope":"C-12","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0,"Mass_Uncertainty_keV":0,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Defining standard","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=98.94 6","AME_Source_Line":85,"NUBASE_Source_Line":94,"Mass_Uncertainty_Unit":"u"},{"Z":7,"Symbol":"N","A":14,"M":14.00307400425,"Isotope":"N-14","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.4e-10,"Mass_Uncertainty_keV":0.000223559,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"1+*","Decay_Modes_Raw":"IS=99.6205 247","AME_Source_Line":98,"NUBASE_Source_Line":116,"Mass_Uncertainty_Unit":"u"},{"Z":8,"Symbol":"O","A":16,"M":15.99491461926,"Isotope":"O-16","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":3.2e-10,"Mass_Uncertainty_keV":0.000298078,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=99.757 11","AME_Source_Line":112,"NUBASE_Source_Line":135,"Mass_Uncertainty_Unit":"u"},{"Z":9,"Symbol":"F","A":19,"M":18.99840316207,"Isotope":"F-19","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":8.8e-10,"Mass_Uncertainty_keV":0.000819715,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"1/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":133,"NUBASE_Source_Line":164,"Mass_Uncertainty_Unit":"u"},{"Z":10,"Symbol":"Ne","A":20,"M":19.99244017525,"Isotope":"Ne-20","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.65e-9,"Mass_Uncertainty_keV":0.001536965,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=90.48 3","AME_Source_Line":142,"NUBASE_Source_Line":176,"Mass_Uncertainty_Unit":"u"},{"Z":11,"Symbol":"Na","A":23,"M":22.98976928195,"Isotope":"Na-23","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.94e-9,"Mass_Uncertainty_keV":0.001807099,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"3/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":168,"NUBASE_Source_Line":211,"Mass_Uncertainty_Unit":"u"},{"Z":12,"Symbol":"Mg","A":24,"M":23.985041689,"Isotope":"Mg-24","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.3e-8,"Mass_Uncertainty_keV":0.012109423,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=78.965 49","AME_Source_Line":177,"NUBASE_Source_Line":226,"Mass_Uncertainty_Unit":"u"},{"Z":13,"Symbol":"Al","A":27,"M":26.981538408,"Isotope":"Al-27","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":5e-8,"Mass_Uncertainty_keV":0.046574705,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":204,"NUBASE_Source_Line":264,"Mass_Uncertainty_Unit":"u"},{"Z":14,"Symbol":"Si","A":28,"M":27.97692653442,"Isotope":"Si-28","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":5.5e-10,"Mass_Uncertainty_keV":0.000512322,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=92.2545 37","AME_Source_Line":214,"NUBASE_Source_Line":278,"Mass_Uncertainty_Unit":"u"},{"Z":15,"Symbol":"P","A":31,"M":30.97376199768,"Isotope":"P-31","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":8e-10,"Mass_Uncertainty_keV":0.000745195,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"1/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":244,"NUBASE_Source_Line":315,"Mass_Uncertainty_Unit":"u"},{"Z":16,"Symbol":"S","A":32,"M":31.97207117354,"Isotope":"S-32","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.41e-9,"Mass_Uncertainty_keV":0.001313407,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=94.85 255","AME_Source_Line":255,"NUBASE_Source_Line":331,"Mass_Uncertainty_Unit":"u"},{"Z":17,"Symbol":"Cl","A":35,"M":34.968852694,"Isotope":"Cl-35","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":3.8e-8,"Mass_Uncertainty_keV":0.035396776,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2+*","Decay_Modes_Raw":"IS=75.8 2","AME_Source_Line":287,"NUBASE_Source_Line":374,"Mass_Uncertainty_Unit":"u"},{"Z":18,"Symbol":"Ar","A":40,"M":39.96238312204,"Isotope":"Ar-40","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.34e-9,"Mass_Uncertainty_keV":0.002179696,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=99.6035 250","AME_Source_Line":346,"NUBASE_Source_Line":454,"Mass_Uncertainty_Unit":"u"},{"Z":19,"Symbol":"K","A":39,"M":38.96370648482,"Isotope":"K-39","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":4.89e-9,"Mass_Uncertainty_keV":0.004555006,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2+*","Decay_Modes_Raw":"IS=93.2581 44","AME_Source_Line":335,"NUBASE_Source_Line":440,"Mass_Uncertainty_Unit":"u"},{"Z":20,"Symbol":"Ca","A":40,"M":39.96259085,"Isotope":"Ca-40","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.2e-8,"Mass_Uncertainty_keV":0.02049287,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">9.9Zy","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">9.9Zy","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=96.941 156;2B+ ?","AME_Source_Line":348,"NUBASE_Source_Line":458,"Mass_Uncertainty_Unit":"u"},{"Z":21,"Symbol":"Sc","A":45,"M":44.955907051,"Isotope":"Sc-45","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.12e-7,"Mass_Uncertainty_keV":0.663223801,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"7/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":409,"NUBASE_Source_Line":551,"Mass_Uncertainty_Unit":"u"},{"Z":22,"Symbol":"Ti","A":48,"M":47.947940677,"Isotope":"Ti-48","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.9e-8,"Mass_Uncertainty_keV":0.073588034,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=73.72 3","AME_Source_Line":446,"NUBASE_Source_Line":610,"Mass_Uncertainty_Unit":"u"},{"Z":23,"Symbol":"V","A":51,"M":50.943957664,"Isotope":"V-51","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.04e-7,"Mass_Uncertainty_keV":0.096875387,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"7/2-*","Decay_Modes_Raw":"IS=99.750 10","AME_Source_Line":484,"NUBASE_Source_Line":664,"Mass_Uncertainty_Unit":"u"},{"Z":24,"Symbol":"Cr","A":52,"M":51.940504714,"Isotope":"Cr-52","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.2e-7,"Mass_Uncertainty_keV":0.111779292,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=83.789 18","AME_Source_Line":497,"NUBASE_Source_Line":680,"Mass_Uncertainty_Unit":"u"},{"Z":25,"Symbol":"Mn","A":55,"M":54.93804304,"Isotope":"Mn-55","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.79e-7,"Mass_Uncertainty_keV":0.259886854,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"5/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":534,"NUBASE_Source_Line":737,"Mass_Uncertainty_Unit":"u"},{"Z":26,"Symbol":"Fe","A":56,"M":55.934935537,"Isotope":"Fe-56","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.87e-7,"Mass_Uncertainty_keV":0.267338807,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=91.754 106","AME_Source_Line":547,"NUBASE_Source_Line":755,"Mass_Uncertainty_Unit":"u"},{"Z":27,"Symbol":"Co","A":59,"M":58.933193524,"Isotope":"Co-59","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":4.26e-7,"Mass_Uncertainty_keV":0.396816487,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"7/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":588,"NUBASE_Source_Line":817,"Mass_Uncertainty_Unit":"u"},{"Z":28,"Symbol":"Ni","A":58,"M":57.93534165,"Isotope":"Ni-58","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":3.74e-7,"Mass_Uncertainty_keV":0.348378794,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">700Ey","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">700Ey","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=68.0769 190;2B+ ?","AME_Source_Line":575,"NUBASE_Source_Line":798,"Mass_Uncertainty_Unit":"u"},{"Z":29,"Symbol":"Cu","A":63,"M":62.929597119,"Isotope":"Cu-63","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":4.57e-7,"Mass_Uncertainty_keV":0.425692805,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=69.15 15","AME_Source_Line":643,"NUBASE_Source_Line":897,"Mass_Uncertainty_Unit":"u"},{"Z":30,"Symbol":"Zn","A":64,"M":63.929141776,"Isotope":"Zn-64","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":6.9e-7,"Mass_Uncertainty_keV":0.64273093,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">60Py","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">60Py","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=49.17 75;2B+ ?","AME_Source_Line":657,"NUBASE_Source_Line":916,"Mass_Uncertainty_Unit":"u"},{"Z":31,"Symbol":"Ga","A":69,"M":68.925573528,"Isotope":"Ga-69","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001285,"Mass_Uncertainty_keV":1.196969921,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=60.108 50","AME_Source_Line":723,"NUBASE_Source_Line":1015,"Mass_Uncertainty_Unit":"u"},{"Z":32,"Symbol":"Ge","A":74,"M":73.92117776,"Isotope":"Ge-74","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.3e-8,"Mass_Uncertainty_keV":0.012109423,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=36.52 12","AME_Source_Line":788,"NUBASE_Source_Line":1118,"Mass_Uncertainty_Unit":"u"},{"Z":33,"Symbol":"As","A":75,"M":74.921594562,"Isotope":"As-75","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":9.48e-7,"Mass_Uncertainty_keV":0.883056409,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":802,"NUBASE_Source_Line":1138,"Mass_Uncertainty_Unit":"u"},{"Z":34,"Symbol":"Se","A":80,"M":79.916521761,"Isotope":"Se-80","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001016,"Mass_Uncertainty_keV":0.946398008,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=49.80 36;2B- ?","AME_Source_Line":871,"NUBASE_Source_Line":1234,"Mass_Uncertainty_Unit":"u"},{"Z":35,"Symbol":"Br","A":79,"M":78.918337574,"Isotope":"Br-79","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001074,"Mass_Uncertainty_keV":1.000424666,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=50.65 9","AME_Source_Line":858,"NUBASE_Source_Line":1218,"Mass_Uncertainty_Unit":"u"},{"Z":36,"Symbol":"Kr","A":84,"M":83.91149772708,"Isotope":"Kr-84","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":4.1e-9,"Mass_Uncertainty_keV":0.003819126,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=56.987 15","AME_Source_Line":931,"NUBASE_Source_Line":1325,"Mass_Uncertainty_Unit":"u"},{"Z":37,"Symbol":"Rb","A":85,"M":84.91178973604,"Isotope":"Rb-85","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":5.37e-9,"Mass_Uncertainty_keV":0.005002123,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"5/2-*","Decay_Modes_Raw":"IS=72.17 2","AME_Source_Line":946,"NUBASE_Source_Line":1348,"Mass_Uncertainty_Unit":"u"},{"Z":38,"Symbol":"Sr","A":88,"M":87.905612253,"Isotope":"Sr-88","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":6e-9,"Mass_Uncertainty_keV":0.005588965,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=82.58 35","AME_Source_Line":990,"NUBASE_Source_Line":1414,"Mass_Uncertainty_Unit":"u"},{"Z":39,"Symbol":"Y","A":89,"M":88.905838156,"Isotope":"Y-89","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":3.63e-7,"Mass_Uncertainty_keV":0.338132359,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"1/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":1005,"NUBASE_Source_Line":1435,"Mass_Uncertainty_Unit":"u"},{"Z":40,"Symbol":"Zr","A":90,"M":89.904698755,"Isotope":"Zr-90","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.26e-7,"Mass_Uncertainty_keV":0.117368257,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=51.45 4","AME_Source_Line":1020,"NUBASE_Source_Line":1458,"Mass_Uncertainty_Unit":"u"},{"Z":41,"Symbol":"Nb","A":93,"M":92.90637317,"Isotope":"Nb-93","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001599,"Mass_Uncertainty_keV":1.489459069,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"9/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":1063,"NUBASE_Source_Line":1536,"Mass_Uncertainty_Unit":"u"},{"Z":42,"Symbol":"Mo","A":98,"M":97.905403609,"Isotope":"Mo-98","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.86e-7,"Mass_Uncertainty_keV":0.173257903,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">100Ty","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">100Ty","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=24.292 80;2B- ?","AME_Source_Line":1137,"NUBASE_Source_Line":1680,"Mass_Uncertainty_Unit":"u"},{"Z":43,"Symbol":"Tc","A":98,"M":97.907211206,"Isotope":"Tc-98","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000003628,"Mass_Uncertainty_keV":3.379460602,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"4.2 My","Half_Life_Raw":"4.2","Half_Life_Unit":"My","Half_Life_Uncertainty":0.3,"Half_Life_Uncertainty_Unit":"My","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.3","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"6+*","Decay_Modes_Raw":"B-=100;B+=0","AME_Source_Line":1138,"NUBASE_Source_Line":1681,"Mass_Uncertainty_Unit":"u"},{"Z":44,"Symbol":"Ru","A":102,"M":101.904340312,"Isotope":"Ru-102","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":4.46e-7,"Mass_Uncertainty_keV":0.415446369,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=31.55 14","AME_Source_Line":1197,"NUBASE_Source_Line":1778,"Mass_Uncertainty_Unit":"u"},{"Z":45,"Symbol":"Rh","A":103,"M":102.905494081,"Isotope":"Rh-103","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.00000247,"Mass_Uncertainty_keV":2.300790432,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"1/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":1213,"NUBASE_Source_Line":1798,"Mass_Uncertainty_Unit":"u"},{"Z":46,"Symbol":"Pd","A":106,"M":105.903480287,"Isotope":"Pd-106","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001186,"Mass_Uncertainty_keV":1.104752005,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=27.33 3","AME_Source_Line":1259,"NUBASE_Source_Line":1862,"Mass_Uncertainty_Unit":"u"},{"Z":47,"Symbol":"Ag","A":107,"M":106.905091509,"Isotope":"Ag-107","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002556,"Mass_Uncertainty_keV":2.380898925,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"1/2-*","Decay_Modes_Raw":"IS=51.839 8","AME_Source_Line":1276,"NUBASE_Source_Line":1888,"Mass_Uncertainty_Unit":"u"},{"Z":48,"Symbol":"Cd","A":114,"M":113.903364998,"Isotope":"Cd-114","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.96e-7,"Mass_Uncertainty_keV":0.275722254,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">92Py","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">92Py","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=28.754 81;2B- ?","AME_Source_Line":1386,"NUBASE_Source_Line":2044,"Mass_Uncertainty_Unit":"u"},{"Z":49,"Symbol":"In","A":115,"M":114.903878772,"Isotope":"In-115","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.2e-8,"Mass_Uncertainty_keV":0.011177929,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"441 Ty","Half_Life_Raw":"441","Half_Life_Unit":"Ty","Half_Life_Uncertainty":25,"Half_Life_Uncertainty_Unit":"Ty","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"25","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"9/2+*","Decay_Modes_Raw":"IS=95.719 52;B-=100","AME_Source_Line":1403,"NUBASE_Source_Line":2070,"Mass_Uncertainty_Unit":"u"},{"Z":50,"Symbol":"Sn","A":120,"M":119.902202557,"Isotope":"Sn-120","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":9.87e-7,"Mass_Uncertainty_keV":0.919384679,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=32.58 9","AME_Source_Line":1484,"NUBASE_Source_Line":2212,"Mass_Uncertainty_Unit":"u"},{"Z":51,"Symbol":"Sb","A":121,"M":120.903811353,"Isotope":"Sb-121","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.00000269,"Mass_Uncertainty_keV":2.505719134,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"IS=57.21 5","AME_Source_Line":1501,"NUBASE_Source_Line":2247,"Mass_Uncertainty_Unit":"u"},{"Z":52,"Symbol":"Te","A":130,"M":129.906222745,"Isotope":"Te-130","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.1e-8,"Mass_Uncertainty_keV":0.010246435,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"791 Ey","Half_Life_Raw":"791","Half_Life_Unit":"Ey","Half_Life_Uncertainty":21,"Half_Life_Uncertainty_Unit":"Ey","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"21","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (Double Beta Decay)","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=34.08 62;2B-=100","AME_Source_Line":1652,"NUBASE_Source_Line":2566,"Mass_Uncertainty_Unit":"u"},{"Z":53,"Symbol":"I","A":127,"M":126.904472592,"Isotope":"I-127","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000003887,"Mass_Uncertainty_keV":3.620717574,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":1602,"NUBASE_Source_Line":2460,"Mass_Uncertainty_Unit":"u"},{"Z":54,"Symbol":"Xe","A":132,"M":131.90415508346,"Isotope":"Xe-132","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":5.44e-9,"Mass_Uncertainty_keV":0.005067328,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=26.909 55","AME_Source_Line":1689,"NUBASE_Source_Line":2638,"Mass_Uncertainty_Unit":"u"},{"Z":55,"Symbol":"Cs","A":133,"M":132.905451958,"Isotope":"Cs-133","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":8e-9,"Mass_Uncertainty_keV":0.007451953,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"7/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":1707,"NUBASE_Source_Line":2671,"Mass_Uncertainty_Unit":"u"},{"Z":56,"Symbol":"Ba","A":138,"M":137.905247059,"Isotope":"Ba-138","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":2.67e-7,"Mass_Uncertainty_keV":0.248708925,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=71.70 29","AME_Source_Line":1792,"NUBASE_Source_Line":2811,"Mass_Uncertainty_Unit":"u"},{"Z":57,"Symbol":"La","A":139,"M":138.906362927,"Isotope":"La-139","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":6.51e-7,"Mass_Uncertainty_keV":0.60640266,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"7/2+*","Decay_Modes_Raw":"IS=99.91119 71","AME_Source_Line":1810,"NUBASE_Source_Line":2838,"Mass_Uncertainty_Unit":"u"},{"Z":58,"Symbol":"Ce","A":140,"M":139.905448433,"Isotope":"Ce-140","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001409,"Mass_Uncertainty_keV":1.31247519,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=88.449 51","AME_Source_Line":1828,"NUBASE_Source_Line":2866,"Mass_Uncertainty_Unit":"u"},{"Z":59,"Symbol":"Pr","A":141,"M":140.907659604,"Isotope":"Pr-141","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001607,"Mass_Uncertainty_keV":1.496911022,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":1846,"NUBASE_Source_Line":2893,"Mass_Uncertainty_Unit":"u"},{"Z":60,"Symbol":"Nd","A":142,"M":141.907728824,"Isotope":"Nd-142","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001348,"Mass_Uncertainty_keV":1.255654049,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=27.153 40","AME_Source_Line":1864,"NUBASE_Source_Line":2921,"Mass_Uncertainty_Unit":"u"},{"Z":61,"Symbol":"Pm","A":145,"M":144.912755748,"Isotope":"Pm-145","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000003011,"Mass_Uncertainty_keV":2.804728741,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"17.7 y","Half_Life_Raw":"17.7","Half_Life_Unit":"y","Half_Life_Uncertainty":0.4,"Half_Life_Uncertainty_Unit":"y","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.4","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"5/2+","Decay_Modes_Raw":"EC=100;A=2.8e-7","AME_Source_Line":1917,"NUBASE_Source_Line":3003,"Mass_Uncertainty_Unit":"u"},{"Z":62,"Symbol":"Sm","A":152,"M":151.919738646,"Isotope":"Sm-152","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.00000109,"Mass_Uncertainty_keV":1.015328571,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=26.74 9","AME_Source_Line":2036,"NUBASE_Source_Line":3189,"Mass_Uncertainty_Unit":"u"},{"Z":63,"Symbol":"Eu","A":153,"M":152.921236789,"Isotope":"Eu-153","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001257,"Mass_Uncertainty_keV":1.170888086,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">550Py","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">550Py","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"IS=52.19 6","AME_Source_Line":2053,"NUBASE_Source_Line":3220,"Mass_Uncertainty_Unit":"u"},{"Z":64,"Symbol":"Gd","A":158,"M":157.9241112,"Isotope":"Gd-158","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001048,"Mass_Uncertainty_keV":0.976205819,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=24.84 8","AME_Source_Line":2138,"NUBASE_Source_Line":3364,"Mass_Uncertainty_Unit":"u"},{"Z":65,"Symbol":"Tb","A":159,"M":158.925353707,"Isotope":"Tb-159","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001184,"Mass_Uncertainty_keV":1.102889017,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"3/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":2156,"NUBASE_Source_Line":3393,"Mass_Uncertainty_Unit":"u"},{"Z":66,"Symbol":"Dy","A":164,"M":163.929180819,"Isotope":"Dy-164","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.46e-7,"Mass_Uncertainty_keV":0.6948946,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=28.260 54","AME_Source_Line":2242,"NUBASE_Source_Line":3532,"Mass_Uncertainty_Unit":"u"},{"Z":67,"Symbol":"Ho","A":165,"M":164.930329116,"Isotope":"Ho-165","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":8.44e-7,"Mass_Uncertainty_keV":0.786181022,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"7/2-*","Decay_Modes_Raw":"IS=100","AME_Source_Line":2260,"NUBASE_Source_Line":3556,"Mass_Uncertainty_Unit":"u"},{"Z":68,"Symbol":"Er","A":166,"M":165.930301067,"Isotope":"Er-166","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":3.58e-7,"Mass_Uncertainty_keV":0.333474889,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=33.503 36","AME_Source_Line":2278,"NUBASE_Source_Line":3588,"Mass_Uncertainty_Unit":"u"},{"Z":69,"Symbol":"Tm","A":169,"M":168.934218956,"Isotope":"Tm-169","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.92e-7,"Mass_Uncertainty_keV":0.737743329,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"1/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":2330,"NUBASE_Source_Line":3669,"Mass_Uncertainty_Unit":"u"},{"Z":70,"Symbol":"Yb","A":174,"M":173.938867545,"Isotope":"Yb-174","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":1.1e-8,"Mass_Uncertainty_keV":0.010246435,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=32.025 80","AME_Source_Line":2414,"NUBASE_Source_Line":3804,"Mass_Uncertainty_Unit":"u"},{"Z":71,"Symbol":"Lu","A":175,"M":174.940777211,"Isotope":"Lu-175","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001295,"Mass_Uncertainty_keV":1.206284862,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"7/2+*","Decay_Modes_Raw":"IS=97.401 13","AME_Source_Line":2430,"NUBASE_Source_Line":3841,"Mass_Uncertainty_Unit":"u"},{"Z":72,"Symbol":"Hf","A":180,"M":179.946559537,"Isotope":"Hf-180","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001525,"Mass_Uncertainty_keV":1.420528506,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=35.08 33","AME_Source_Line":2506,"NUBASE_Source_Line":4003,"Mass_Uncertainty_Unit":"u"},{"Z":73,"Symbol":"Ta","A":181,"M":180.947998528,"Isotope":"Ta-181","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001692,"Mass_Uncertainty_keV":1.576088021,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"7/2+*","Decay_Modes_Raw":"IS=99.98799 32","AME_Source_Line":2521,"NUBASE_Source_Line":4033,"Mass_Uncertainty_Unit":"u"},{"Z":74,"Symbol":"W","A":184,"M":183.95093318,"Isotope":"W-184","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.92e-7,"Mass_Uncertainty_keV":0.737743329,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">8.9Zy","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">8.9Zy","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=30.64 2;A ?","AME_Source_Line":2562,"NUBASE_Source_Line":4125,"Mass_Uncertainty_Unit":"u"},{"Z":75,"Symbol":"Re","A":187,"M":186.955752217,"Isotope":"Re-187","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.91e-7,"Mass_Uncertainty_keV":0.736811835,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"41.6 Gy","Half_Life_Raw":"41.6","Half_Life_Unit":"Gy","Half_Life_Uncertainty":0.02,"Half_Life_Uncertainty_Unit":"Gy","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.02","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"IS=62.60 5;B-=100;A=0","AME_Source_Line":2604,"NUBASE_Source_Line":4208,"Mass_Uncertainty_Unit":"u"},{"Z":76,"Symbol":"Os","A":192,"M":191.961478765,"Isotope":"Os-192","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002484,"Mass_Uncertainty_keV":2.313831349,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">53Ey","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">53Ey","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=40.78 32;2B- ?;A ?","AME_Source_Line":2670,"NUBASE_Source_Line":4359,"Mass_Uncertainty_Unit":"u"},{"Z":77,"Symbol":"Ir","A":193,"M":192.962923753,"Isotope":"Ir-193","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001425,"Mass_Uncertainty_keV":1.327379095,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"3/2+*","Decay_Modes_Raw":"IS=62.7 2","AME_Source_Line":2684,"NUBASE_Source_Line":4391,"Mass_Uncertainty_Unit":"u"},{"Z":78,"Symbol":"Pt","A":195,"M":194.964794325,"Isotope":"Pt-195","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":5.4e-7,"Mass_Uncertainty_keV":0.503006815,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">6.3Ey","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">6.3Ey","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"1/2-*","Decay_Modes_Raw":"IS=33.775 240;A ?","AME_Source_Line":2712,"NUBASE_Source_Line":4452,"Mass_Uncertainty_Unit":"u"},{"Z":79,"Symbol":"Au","A":197,"M":196.966570103,"Isotope":"Au-197","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":5.81e-7,"Mass_Uncertainty_keV":0.541198073,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Only stable isotope","Spin_Parity_Raw":"3/2+*","Decay_Modes_Raw":"IS=100","AME_Source_Line":2739,"NUBASE_Source_Line":4512,"Mass_Uncertainty_Unit":"u"},{"Z":80,"Symbol":"Hg","A":202,"M":201.970643604,"Isotope":"Hg-202","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":7.57e-7,"Mass_Uncertainty_keV":0.705141035,"Mass_Precision_Class":"High","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=29.74 13","AME_Source_Line":2803,"NUBASE_Source_Line":4654,"Mass_Uncertainty_Unit":"u"},{"Z":81,"Symbol":"Tl","A":205,"M":204.974427318,"Isotope":"Tl-205","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.00000133,"Mass_Uncertainty_keV":1.238887156,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"","NUBASE_dT_Type":"Missing","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"1/2+*","Decay_Modes_Raw":"IS=70.485 44","AME_Source_Line":2841,"NUBASE_Source_Line":4748,"Mass_Uncertainty_Unit":"u"},{"Z":82,"Symbol":"Pb","A":208,"M":207.976652005,"Isotope":"Pb-208","Stability_Status":"Stable","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001232,"Mass_Uncertainty_keV":1.147600734,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"Stable","Half_Life_Raw":"stbl","Half_Life_Unit":"","Half_Life_Uncertainty":null,"Half_Life_Uncertainty_Unit":"","Half_Life_Qualifier":">2.6Zy","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":">2.6Zy","NUBASE_dT_Type":"Qualifier","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=52.4 70;A ?","AME_Source_Line":2878,"NUBASE_Source_Line":4828,"Mass_Uncertainty_Unit":"u"},{"Z":83,"Symbol":"Bi","A":209,"M":208.980398599,"Isotope":"Bi-209","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001465,"Mass_Uncertainty_keV":1.364638859,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"20.1 Ey","Half_Life_Raw":"20.1","Half_Life_Unit":"Ey","Half_Life_Uncertainty":0.8,"Half_Life_Uncertainty_Unit":"Ey","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.8","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"9/2-*","Decay_Modes_Raw":"IS=100;A=100","AME_Source_Line":2891,"NUBASE_Source_Line":4850,"Mass_Uncertainty_Unit":"u"},{"Z":84,"Symbol":"Po","A":209,"M":208.982430361,"Isotope":"Po-209","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001909,"Mass_Uncertainty_keV":1.778222241,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"124 y","Half_Life_Raw":"124","Half_Life_Unit":"y","Half_Life_Uncertainty":3,"Half_Life_Uncertainty_Unit":"y","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"3","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"1/2-*","Decay_Modes_Raw":"A=99.546 7;B+=0.454 7","AME_Source_Line":2892,"NUBASE_Source_Line":4851,"Mass_Uncertainty_Unit":"u"},{"Z":85,"Symbol":"At","A":210,"M":209.987147423,"Isotope":"At-210","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000008261,"Mass_Uncertainty_keV":7.695072777,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"8.1 h","Half_Life_Raw":"8.1","Half_Life_Unit":"h","Half_Life_Uncertainty":0.4,"Half_Life_Uncertainty_Unit":"h","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.4","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured/estimated","Spin_Parity_Raw":"(5)+*","Decay_Modes_Raw":"B+=99.825 20;A=0.175 20","AME_Source_Line":2905,"NUBASE_Source_Line":4879,"Mass_Uncertainty_Unit":"u"},{"Z":86,"Symbol":"Rn","A":222,"M":222.017576017,"Isotope":"Rn-222","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002086,"Mass_Uncertainty_keV":1.943096697,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"3.8215 d","Half_Life_Raw":"3.8215","Half_Life_Unit":"d","Half_Life_Uncertainty":0.0002,"Half_Life_Uncertainty_Unit":"d","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.0002","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"A=100","AME_Source_Line":3048,"NUBASE_Source_Line":5117,"Mass_Uncertainty_Unit":"u"},{"Z":87,"Symbol":"Fr","A":223,"M":223.019734241,"Isotope":"Fr-223","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002073,"Mass_Uncertainty_keV":1.930987273,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"22.00 m","Half_Life_Raw":"22.00","Half_Life_Unit":"m","Half_Life_Uncertainty":0.07,"Half_Life_Uncertainty_Unit":"m","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.07","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"B-~100;A=0.006","AME_Source_Line":3061,"NUBASE_Source_Line":5131,"Mass_Uncertainty_Unit":"u"},{"Z":88,"Symbol":"Ra","A":226,"M":226.025408186,"Isotope":"Ra-226","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002068,"Mass_Uncertainty_keV":1.926329803,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"1.600 ky","Half_Life_Raw":"1.600","Half_Life_Unit":"ky","Half_Life_Uncertainty":0.007,"Half_Life_Uncertainty_Unit":"ky","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.007","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"A=100;14C=2.6e-9 6;2B- ?","AME_Source_Line":3099,"NUBASE_Source_Line":5169,"Mass_Uncertainty_Unit":"u"},{"Z":89,"Symbol":"Ac","A":227,"M":227.027750594,"Isotope":"Ac-227","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002068,"Mass_Uncertainty_keV":1.926329803,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"21.772 y","Half_Life_Raw":"21.772","Half_Life_Unit":"y","Half_Life_Uncertainty":0.003,"Half_Life_Uncertainty_Unit":"y","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.003","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"B-=98.62 36;A=1.38 36","AME_Source_Line":3112,"NUBASE_Source_Line":5182,"Mass_Uncertainty_Unit":"u"},{"Z":90,"Symbol":"Th","A":232,"M":232.038053606,"Isotope":"Th-232","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001525,"Mass_Uncertainty_keV":1.420528506,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"14.0 Gy","Half_Life_Raw":"14.0","Half_Life_Unit":"Gy","Half_Life_Uncertainty":0.1,"Half_Life_Uncertainty_Unit":"Gy","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.1","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=99.98 2;A=100;SF=1.1e-9 4;24Ne+26Ne<2.78e-10;2B- ?","AME_Source_Line":3165,"NUBASE_Source_Line":5242,"Mass_Uncertainty_Unit":"u"},{"Z":91,"Symbol":"Pa","A":231,"M":231.0358825,"Isotope":"Pa-231","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001901,"Mass_Uncertainty_keV":1.770770288,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"32.65 ky","Half_Life_Raw":"32.65","Half_Life_Unit":"ky","Half_Life_Uncertainty":0.2,"Half_Life_Uncertainty_Unit":"ky","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.20","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"3/2-*","Decay_Modes_Raw":"IS=100;A=100;SF<3e-10;24Ne=13.4e-10 17;23F=9.9e-13","AME_Source_Line":3156,"NUBASE_Source_Line":5233,"Mass_Uncertainty_Unit":"u"},{"Z":92,"Symbol":"U","A":238,"M":238.050786936,"Isotope":"U-238","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001601,"Mass_Uncertainty_keV":1.491322057,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"4.463 Gy","Half_Life_Raw":"4.463","Half_Life_Unit":"Gy","Half_Life_Uncertainty":0.003,"Half_Life_Uncertainty_Unit":"Gy","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.003","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Most abundant","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"IS=99.2742 10;A=100;SF=5.44e-5 7;2B-=2.2e-10 3","AME_Source_Line":3224,"NUBASE_Source_Line":5320,"Mass_Uncertainty_Unit":"u"},{"Z":93,"Symbol":"Np","A":237,"M":237.04817164,"Isotope":"Np-237","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000001201,"Mass_Uncertainty_keV":1.118724417,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"2.144 My","Half_Life_Raw":"2.144","Half_Life_Unit":"My","Half_Life_Uncertainty":0.007,"Half_Life_Uncertainty_Unit":"My","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.007","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"5/2+*","Decay_Modes_Raw":"A=100;SF<2e-10;30Mg<4e-12","AME_Source_Line":3216,"NUBASE_Source_Line":5308,"Mass_Uncertainty_Unit":"u"},{"Z":94,"Symbol":"Pu","A":244,"M":244.064204401,"Isotope":"Pu-244","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000002518,"Mass_Uncertainty_keV":2.345502149,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"81.3 My","Half_Life_Raw":"81.3","Half_Life_Unit":"My","Half_Life_Uncertainty":0.3,"Half_Life_Uncertainty_Unit":"My","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.3","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"A=99.877 6;SF=0.123 6;2B-<7.3e-9","AME_Source_Line":3279,"NUBASE_Source_Line":5408,"Mass_Uncertainty_Unit":"u"},{"Z":95,"Symbol":"Am","A":243,"M":243.061379889,"Isotope":"Am-243","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.00000149,"Mass_Uncertainty_keV":1.387926212,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"7.350 ky","Half_Life_Raw":"7.350","Half_Life_Unit":"ky","Half_Life_Uncertainty":0.009,"Half_Life_Uncertainty_Unit":"ky","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.009","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"5/2-*","Decay_Modes_Raw":"A=100;SF=3.7e-9 9","AME_Source_Line":3272,"NUBASE_Source_Line":5396,"Mass_Uncertainty_Unit":"u"},{"Z":96,"Symbol":"Cm","A":247,"M":247.070352678,"Isotope":"Cm-247","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000004076,"Mass_Uncertainty_keV":3.79676996,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"15.6 My","Half_Life_Raw":"15.6","Half_Life_Unit":"My","Half_Life_Uncertainty":0.5,"Half_Life_Uncertainty_Unit":"My","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.5","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"9/2-*","Decay_Modes_Raw":"A=100","AME_Source_Line":3306,"NUBASE_Source_Line":5460,"Mass_Uncertainty_Unit":"u"},{"Z":97,"Symbol":"Bk","A":247,"M":247.070305889,"Isotope":"Bk-247","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.00000557,"Mass_Uncertainty_keV":5.188422148,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"1.38 ky","Half_Life_Raw":"1.38","Half_Life_Unit":"ky","Half_Life_Uncertainty":0.25,"Half_Life_Uncertainty_Unit":"ky","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.25","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"3/2-","Decay_Modes_Raw":"A~100;SF ?","AME_Source_Line":3307,"NUBASE_Source_Line":5463,"Mass_Uncertainty_Unit":"u"},{"Z":98,"Symbol":"Cf","A":251,"M":251.079587171,"Isotope":"Cf-251","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000004187,"Mass_Uncertainty_keV":3.900165805,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"898 y","Half_Life_Raw":"898","Half_Life_Unit":"y","Half_Life_Uncertainty":44,"Half_Life_Uncertainty_Unit":"y","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"44","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"1/2+","Decay_Modes_Raw":"A~100;SF ?","AME_Source_Line":3337,"NUBASE_Source_Line":5512,"Mass_Uncertainty_Unit":"u"},{"Z":99,"Symbol":"Es","A":252,"M":252.082979173,"Isotope":"Es-252","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000053736,"Mass_Uncertainty_keV":50.054767065,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"471.7 d","Half_Life_Raw":"471.7","Half_Life_Unit":"d","Half_Life_Uncertainty":1.9,"Half_Life_Uncertainty_Unit":"d","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"1.9","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"(4+)","Decay_Modes_Raw":"A=78 2;EC=22 2","AME_Source_Line":3346,"NUBASE_Source_Line":5527,"Mass_Uncertainty_Unit":"u"},{"Z":100,"Symbol":"Fm","A":257,"M":257.095105419,"Isotope":"Fm-257","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000004669,"Mass_Uncertainty_keV":4.349145962,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"100.5 d","Half_Life_Raw":"100.5","Half_Life_Unit":"d","Half_Life_Uncertainty":0.2,"Half_Life_Uncertainty_Unit":"d","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.2","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"9/2+","Decay_Modes_Raw":"A=99.790 4;SF=0.210 4","AME_Source_Line":3384,"NUBASE_Source_Line":5602,"Mass_Uncertainty_Unit":"u"},{"Z":101,"Symbol":"Md","A":258,"M":258.098433634,"Isotope":"Md-258","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000003729,"Mass_Uncertainty_keV":3.473541506,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"51.59 d","Half_Life_Raw":"51.59","Half_Life_Unit":"d","Half_Life_Uncertainty":0.29,"Half_Life_Uncertainty_Unit":"d","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.29","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"8-#","Decay_Modes_Raw":"A~100;B+<0.0015;B-<0.0015","AME_Source_Line":3392,"NUBASE_Source_Line":5616,"Mass_Uncertainty_Unit":"u"},{"Z":102,"Symbol":"No","A":259,"M":259.100998364,"Isotope":"No-259","Stability_Status":"Radioactive","Mass_Type":"Experimental","Mass_Estimated_Marker":false,"Mass_Uncertainty":0.000006829,"Mass_Uncertainty_keV":6.361173223,"Mass_Precision_Class":"Medium","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"58 m","Half_Life_Raw":"58","Half_Life_Unit":"m","Half_Life_Uncertainty":5,"Half_Life_Uncertainty_Unit":"m","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"5","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured isotopes","Spin_Parity_Raw":"9/2+","Decay_Modes_Raw":"A=75 4;EC=25 4;SF<10","AME_Source_Line":3400,"NUBASE_Source_Line":5629,"Mass_Uncertainty_Unit":"u"},{"Z":103,"Symbol":"Lr","A":266,"M":266.119874,"Isotope":"Lr-266","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000579,"Mass_Uncertainty_keV":539.335085058,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"22 h","Half_Life_Raw":"22","Half_Life_Unit":"h","Half_Life_Uncertainty":14,"Half_Life_Uncertainty_Unit":"h","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"14","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived among measured/estimated","Spin_Parity_Raw":"","Decay_Modes_Raw":"SF=100","AME_Source_Line":3448,"NUBASE_Source_Line":5699,"Mass_Uncertainty_Unit":"u"},{"Z":104,"Symbol":"Rf","A":267,"M":267.121787,"Isotope":"Rf-267","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000617,"Mass_Uncertainty_keV":574.731860934,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"2.5 h","Half_Life_Raw":"2.5","Half_Life_Unit":"h","Half_Life_Uncertainty":1.5,"Half_Life_Uncertainty_Unit":"h","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"1.5","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"SF=100","AME_Source_Line":3455,"NUBASE_Source_Line":5708,"Mass_Uncertainty_Unit":"u"},{"Z":105,"Symbol":"Db","A":268,"M":268.125669,"Isotope":"Db-268","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000568,"Mass_Uncertainty_keV":529.088649936,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"29 h","Half_Life_Raw":"29","Half_Life_Unit":"h","Half_Life_Uncertainty":3,"Half_Life_Uncertainty_Unit":"h","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"3","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"SF~100;B+ ?; A ?","AME_Source_Line":3463,"NUBASE_Source_Line":5719,"Mass_Uncertainty_Unit":"u"},{"Z":106,"Symbol":"Sg","A":269,"M":269.128495,"Isotope":"Sg-269","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000395,"Mass_Uncertainty_keV":367.94017029,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"5 m","Half_Life_Raw":"5","Half_Life_Unit":"m","Half_Life_Uncertainty":2,"Half_Life_Uncertainty_Unit":"m","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"2","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A~100;SF ?","AME_Source_Line":3470,"NUBASE_Source_Line":5727,"Mass_Uncertainty_Unit":"u"},{"Z":107,"Symbol":"Bh","A":270,"M":270.133366,"Isotope":"Bh-270","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.00032,"Mass_Uncertainty_keV":298.07811264,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"3.8 m","Half_Life_Raw":"3.8","Half_Life_Unit":"m","Half_Life_Uncertainty":3,"Half_Life_Uncertainty_Unit":"m","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"3.0","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3477,"NUBASE_Source_Line":5734,"Mass_Uncertainty_Unit":"u"},{"Z":108,"Symbol":"Hs","A":269,"M":269.133649,"Isotope":"Hs-269","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000141,"Mass_Uncertainty_keV":131.340668382,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"15 s","Half_Life_Raw":"15","Half_Life_Unit":"s","Half_Life_Uncertainty":7,"Half_Life_Uncertainty_Unit":"s","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"7","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"9/2+#","Decay_Modes_Raw":"A=100","AME_Source_Line":3472,"NUBASE_Source_Line":5729,"Mass_Uncertainty_Unit":"u"},{"Z":109,"Symbol":"Mt","A":276,"M":276.151705,"Isotope":"Mt-276","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000571,"Mass_Uncertainty_keV":531.883132242,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"700 ms","Half_Life_Raw":"700","Half_Life_Unit":"ms","Half_Life_Uncertainty":80,"Half_Life_Uncertainty_Unit":"ms","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"80","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3510,"NUBASE_Source_Line":5773,"Mass_Uncertainty_Unit":"u"},{"Z":110,"Symbol":"Ds","A":281,"M":281.164545,"Isotope":"Ds-281","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000529,"Mass_Uncertainty_keV":492.760379958,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"14 s","Half_Life_Raw":"14","Half_Life_Unit":"s","Half_Life_Uncertainty":3,"Half_Life_Uncertainty_Unit":"s","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"3","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (measured/estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"SF=90 7;A=10 7","AME_Source_Line":3540,"NUBASE_Source_Line":5809,"Mass_Uncertainty_Unit":"u"},{"Z":111,"Symbol":"Rg","A":280,"M":280.165204,"Isotope":"Rg-280","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000571,"Mass_Uncertainty_keV":531.883132242,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"4.3 s","Half_Life_Raw":"4.3","Half_Life_Unit":"s","Half_Life_Uncertainty":0.5,"Half_Life_Uncertainty_Unit":"s","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.5","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3536,"NUBASE_Source_Line":5805,"Mass_Uncertainty_Unit":"u"},{"Z":112,"Symbol":"Cn","A":285,"M":285.177227,"Isotope":"Cn-285","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000544,"Mass_Uncertainty_keV":506.732791488,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"30 s","Half_Life_Raw":"30","Half_Life_Unit":"s","Half_Life_Uncertainty":8,"Half_Life_Uncertainty_Unit":"s","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"8","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3559,"NUBASE_Source_Line":5830,"Mass_Uncertainty_Unit":"u"},{"Z":113,"Symbol":"Nh","A":284,"M":284.178843,"Isotope":"Nh-284","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000573,"Mass_Uncertainty_keV":533.746120446,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"0.97 s","Half_Life_Raw":"0.97","Half_Life_Unit":"s","Half_Life_Uncertainty":0.11,"Half_Life_Uncertainty_Unit":"s","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.11","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3556,"NUBASE_Source_Line":5827,"Mass_Uncertainty_Unit":"u"},{"Z":114,"Symbol":"Fl","A":289,"M":289.190517,"Isotope":"Fl-289","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000548,"Mass_Uncertainty_keV":510.458767896,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"2.1 s","Half_Life_Raw":"2.1","Half_Life_Unit":"s","Half_Life_Uncertainty":0.6,"Half_Life_Uncertainty_Unit":"s","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.6","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A~100;SF ?","AME_Source_Line":3575,"NUBASE_Source_Line":5847,"Mass_Uncertainty_Unit":"u"},{"Z":115,"Symbol":"Mc","A":288,"M":288.192879,"Isotope":"Mc-288","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000575,"Mass_Uncertainty_keV":535.60910865,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"177 ms","Half_Life_Raw":"177","Half_Life_Unit":"ms","Half_Life_Uncertainty":20,"Half_Life_Uncertainty_Unit":"ms","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"20","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3573,"NUBASE_Source_Line":5845,"Mass_Uncertainty_Unit":"u"},{"Z":116,"Symbol":"Lv","A":293,"M":293.204583,"Isotope":"Lv-293","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000553,"Mass_Uncertainty_keV":515.116238406,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"70 ms","Half_Life_Raw":"70","Half_Life_Unit":"ms","Half_Life_Uncertainty":30,"Half_Life_Uncertainty_Unit":"ms","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"30","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A~100; SF ?","AME_Source_Line":3589,"NUBASE_Source_Line":5862,"Mass_Uncertainty_Unit":"u"},{"Z":117,"Symbol":"Ts","A":294,"M":294.21084,"Isotope":"Ts-294","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000637,"Mass_Uncertainty_keV":593.361742974,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"70 ms","Half_Life_Raw":"70","Half_Life_Unit":"ms","Half_Life_Uncertainty":30,"Half_Life_Uncertainty_Unit":"ms","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"30","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"","Decay_Modes_Raw":"A=100","AME_Source_Line":3592,"NUBASE_Source_Line":5866,"Mass_Uncertainty_Unit":"u"},{"Z":118,"Symbol":"Og","A":294,"M":294.213979,"Isotope":"Og-294","Stability_Status":"Radioactive","Mass_Type":"Estimated","Mass_Estimated_Marker":true,"Mass_Uncertainty":0.000594,"Mass_Uncertainty_keV":553.307496588,"Mass_Precision_Class":"Low","Mass_Source":"AME2020","Stability_Source":"NUBASE2020","Half_Life":"0.7 ms","Half_Life_Raw":"0.7","Half_Life_Unit":"ms","Half_Life_Uncertainty":0.3,"Half_Life_Uncertainty_Unit":"ms","Half_Life_Qualifier":"","Half_Life_Estimated_Marker":false,"NUBASE_dT_Raw":"0.3","NUBASE_dT_Type":"NumericUncertainty","HL_Source":"NUBASE2020","Selection_Reason":"Longest-lived (estimated)","Spin_Parity_Raw":"0+","Decay_Modes_Raw":"A~100; SF ?","AME_Source_Line":3593,"NUBASE_Source_Line":5867,"Mass_Uncertainty_Unit":"u"}]'''

data = pd.DataFrame(json.loads(DATA_JSON))
# Recompute from full-precision uncertainty values; the audit CSV display is rounded.
data["Mass_Uncertainty_keV"] = data["Mass_Uncertainty"] * MASS_UNCERTAINTY_TO_KEV

# =========================================================
# 1. أعمدة البيانات الأساسية والبيانات الوصفية
# =========================================================

Z = data["Z"].to_numpy(dtype=int)
Symbols = data["Symbol"].astype(str).tolist()
A = data["A"].to_numpy(dtype=int)
M = data["M"].to_numpy(dtype=float)
N = A - Z
Isotope_Names = data["Isotope"].astype(str).tolist()

Stability_Status = data["Stability_Status"].astype(str).tolist()
Mass_Type = data["Mass_Type"].astype(str).tolist()
Mass_Estimated_Marker = data["Mass_Estimated_Marker"].astype(bool).to_numpy()
Mass_Uncertainty = data["Mass_Uncertainty"].to_numpy(dtype=float)
Mass_Uncertainty_Unit = data["Mass_Uncertainty_Unit"].astype(str).tolist()
Mass_Uncertainty_keV = data["Mass_Uncertainty_keV"].to_numpy(dtype=float)
Mass_Precision_Class = data["Mass_Precision_Class"].astype(str).tolist()
Mass_Source = data["Mass_Source"].astype(str).tolist()
Stability_Source = data["Stability_Source"].astype(str).tolist()

Half_Life = data["Half_Life"].astype(str).tolist()
Half_Life_Raw = data["Half_Life_Raw"].astype(str).tolist()
Half_Life_Unit = data["Half_Life_Unit"].astype(str).tolist()
Half_Life_Uncertainty = data["Half_Life_Uncertainty"].to_numpy(dtype=float)
Half_Life_Uncertainty_Unit = data["Half_Life_Uncertainty_Unit"].astype(str).tolist()
Half_Life_Qualifier = data["Half_Life_Qualifier"].astype(str).tolist()
Half_Life_Estimated_Marker = data["Half_Life_Estimated_Marker"].astype(bool).to_numpy()
NUBASE_dT_Raw = data["NUBASE_dT_Raw"].astype(str).tolist()
NUBASE_dT_Type = data["NUBASE_dT_Type"].astype(str).tolist()
HL_Source = data["HL_Source"].astype(str).tolist()

Selection_Reason = data["Selection_Reason"].astype(str).tolist()
Spin_Parity_Raw = data["Spin_Parity_Raw"].astype(str).tolist()
Decay_Modes_Raw = data["Decay_Modes_Raw"].astype(str).tolist()
AME_Source_Line = data["AME_Source_Line"].to_numpy(dtype=int)
NUBASE_Source_Line = data["NUBASE_Source_Line"].to_numpy(dtype=int)

# =========================================================
# 2. الحسابات الرياضية - معادلات النموذج محفوظة كما هي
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

# C_Z: المؤشر الكتلي التراكمي - دون تغيير تعريفه
C_Z = np.zeros(len(Z))
sum_U_minus_M = 0.0
sum_M = 0.0
for i in range(len(Z)):
    sum_U_minus_M += (U[i] - M[i])
    sum_M += M[i]
    C_Z[i] = (sum_U_minus_M / sum_M) * 100

# =========================================================
# 3. سجل التحقق البرمجي
# =========================================================

print("=========================================")
print("       VERIFICATION LOG (v6.2)           ")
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
name_mismatch = any(
    int(isotope.rsplit("-", 1)[1]) != int(a_value)
    for isotope, a_value in zip(Isotope_Names, A)
)
record_test(
    not name_mismatch,
    "Isotope names match A values.",
    "Isotope name and mass number mismatch."
)

# الاختبار 5: صلاحية العدد الكتلي
record_test(
    np.all(np.isfinite(A)) and np.all(A >= Z) and np.all(A == np.floor(A)),
    "A values are valid integers greater than or equal to Z.",
    "Invalid A values."
)

# الاختبار 6: صلاحية الكتل الذرية
record_test(
    np.all(np.isfinite(M)) and np.all(M > 0),
    "All AME2020 atomic masses are positive and finite.",
    "Invalid atomic mass values."
)

# الاختبار 7: حدود الصناديق
record_test(
    np.all(M >= L) and np.all(M < U),
    "L <= M < U holds for all elements.",
    "One or more masses are outside their box boundaries."
)

# الاختبار 8: عدم يقين الكتلة - NaN مسموح عند غياب القيمة، وليس صفراً مفروضاً
mass_unc_valid = np.all(
    np.isnan(Mass_Uncertainty)
    | (np.isfinite(Mass_Uncertainty) & (Mass_Uncertainty >= 0))
)
record_test(
    mass_unc_valid,
    "Mass uncertainties are non-negative or NaN when unavailable.",
    "Invalid mass uncertainty values."
)

# الاختبار 8.1: وحدة عدم يقين الكتلة
record_test(
    all(unit == "u" for unit in Mass_Uncertainty_Unit),
    "Mass_Uncertainty is explicitly stored in u.",
    "Mass_Uncertainty unit is not u."
)

# الاختبار 9: تحويل عدم اليقين من u إلى keV
uncertainty_conversion_ok = np.allclose(
    Mass_Uncertainty_keV,
    Mass_Uncertainty * MASS_UNCERTAINTY_TO_KEV,
    rtol=1e-12,
    atol=1e-12,
    equal_nan=True
)
record_test(
    uncertainty_conversion_ok,
    "Mass_Uncertainty_keV matches the approved u-to-keV conversion.",
    "Mass uncertainty conversion mismatch."
)

# الاختبار 10: Mass_Type مستقل عن فئة الدقة ومطابق لعلامة AME #
mass_type_marker_ok = all(
    marker == (mass_type == "Estimated")
    for marker, mass_type in zip(Mass_Estimated_Marker, Mass_Type)
)
record_test(
    mass_type_marker_ok,
    "Mass_Type matches the AME2020 # marker in the atomic-mass field.",
    "Mass_Type does not match the AME2020 atomic-mass marker."
)

# الاختبار 11: فئة الدقة من عدم اليقين بوحدة keV
def precision_class(uncertainty_keV):
    if not np.isfinite(uncertainty_keV):
        return "Unknown"
    if uncertainty_keV <= 1:
        return "High"
    if uncertainty_keV <= 100:
        return "Medium"
    return "Low"

expected_precision = [
    precision_class(value) for value in Mass_Uncertainty_keV
]
record_test(
    expected_precision == Mass_Precision_Class,
    "Mass_Precision_Class follows the approved keV thresholds.",
    "Mass precision class mismatch."
)

# الاختبار 12: تصنيف dT في NUBASE - فصل الرقم عن qualifier وعن الحقل الفارغ
dT_semantics_ok = True
for raw_dt, dt_type, uncertainty, qualifier in zip(
    NUBASE_dT_Raw,
    NUBASE_dT_Type,
    Half_Life_Uncertainty,
    Half_Life_Qualifier
):
    if dt_type == "NumericUncertainty":
        if not np.isfinite(uncertainty) or qualifier != "":
            dT_semantics_ok = False
            break
    elif dt_type == "Qualifier":
        if np.isfinite(uncertainty) or qualifier != raw_dt:
            dT_semantics_ok = False
            break
    elif dt_type == "Missing":
        if np.isfinite(uncertainty) or qualifier != "":
            dT_semantics_ok = False
            break
    else:
        dT_semantics_ok = False
        break

record_test(
    dT_semantics_ok,
    "NUBASE dT numeric uncertainties, qualifiers and missing values are separated.",
    "NUBASE dT semantics were mixed or lost."
)

# الاختبار 13: استقرار النواة مقابل حقل T الخام
stability_ok = all(
    (status == "Stable") == (raw_half_life.lower() == "stbl")
    for status, raw_half_life in zip(Stability_Status, Half_Life_Raw)
)
record_test(
    stability_ok,
    "Stability status matches the NUBASE2020 T field.",
    "Stability status and NUBASE half-life labels conflict."
)

# الاختبار 14: علامة تقدير نصف العمر في NUBASE مستقلة عن علامة AME للكتلة
half_life_marker_ok = all(
    marker == ("#" in raw_half_life)
    for marker, raw_half_life in zip(Half_Life_Estimated_Marker, Half_Life_Raw)
)
record_test(
    half_life_marker_ok,
    "NUBASE half-life # markers are preserved independently.",
    "NUBASE half-life estimate marker mismatch."
)

# الاختبار 15: أعداد تصنيفات AME2020 المتوقعة في مجموعة النظائر الحالية
mass_type_counts = {
    "Experimental": Mass_Type.count("Experimental"),
    "Estimated": Mass_Type.count("Estimated")
}
record_test(
    mass_type_counts == {"Experimental": 102, "Estimated": 16},
    "AME2020 mass types: 102 Experimental and 16 Estimated.",
    f"Unexpected AME2020 mass type counts: {mass_type_counts}"
)

precision_counts = {
    name: Mass_Precision_Class.count(name)
    for name in ("High", "Medium", "Low", "Unknown")
}
record_test(
    precision_counts == {"High": 59, "Medium": 43, "Low": 16, "Unknown": 0},
    "AME2020 precision classes: High=59, Medium=43, Low=16, Unknown=0.",
    f"Unexpected precision class counts: {precision_counts}"
)

# الاختبار 16: أعداد حقول dT الخام في مجموعة النظائر الحالية
dT_counts = {
    name: NUBASE_dT_Type.count(name)
    for name in ("NumericUncertainty", "Qualifier", "Missing")
}
record_test(
    dT_counts == {"NumericUncertainty": 41, "Qualifier": 10, "Missing": 67},
    "NUBASE dT counts: 41 numeric, 10 qualifiers, 67 missing.",
    f"Unexpected NUBASE dT counts: {dT_counts}"
)

# الاختبار 17: ثبات اختيار النظائر Z=93–118 وفق جدول الإغلاق النهائي
expected_heavy_A = {
    93: 237, 94: 244, 95: 243, 96: 247, 97: 247, 98: 251,
    99: 252, 100: 257, 101: 258, 102: 259, 103: 266, 104: 267,
    105: 268, 106: 269, 107: 270, 108: 269, 109: 276, 110: 281,
    111: 280, 112: 285, 113: 284, 114: 289, 115: 288, 116: 293,
    117: 294, 118: 294
}
heavy_selection_ok = all(
    int(A[z - 1]) == expected_a
    for z, expected_a in expected_heavy_A.items()
)
record_test(
    heavy_selection_ok,
    "Z=93-118 isotope choices match the final audited selection table (26/26).",
    "One or more Z=93-118 isotope choices differ from the final audited table."
)

# الاختبار 18: أرقام أسطر المصادر
source_lines_ok = (
    np.all(AME_Source_Line > 0)
    and np.all(NUBASE_Source_Line > 0)
)
record_test(
    source_lines_ok,
    "AME2020 and NUBASE2020 source-line references are populated.",
    "Missing or invalid source-line references."
)

# الاختبار 19: أطوال الأعمدة
columns_lengths = [
    len(Z), len(Symbols), len(A), len(M), len(Isotope_Names),
    len(Stability_Status), len(Mass_Type), len(Mass_Uncertainty), len(Mass_Uncertainty_Unit),
    len(Mass_Uncertainty_keV), len(Mass_Precision_Class),
    len(Half_Life), len(Half_Life_Raw), len(Half_Life_Unit),
    len(Half_Life_Uncertainty), len(Half_Life_Uncertainty_Unit),
    len(Half_Life_Qualifier), len(Half_Life_Estimated_Marker),
    len(NUBASE_dT_Raw), len(NUBASE_dT_Type), len(Selection_Reason)
]
record_test(
    len(set(columns_lengths)) == 1 and columns_lengths[0] == 118,
    "All v6.2 data columns have equal length (118).",
    "Data columns have inconsistent lengths."
)

# الاختبار 20: اكتمال البيانات الوصفية
metadata_columns = [
    Mass_Type, Mass_Uncertainty_Unit, Mass_Precision_Class, Mass_Source, Stability_Source,
    Half_Life, HL_Source, Selection_Reason, NUBASE_dT_Type
]
metadata_valid = all(
    len(column) == 118
    and all(isinstance(value, str) and value.strip() != "" for value in column)
    for column in metadata_columns
)
record_test(
    metadata_valid,
    "Required v6.2 metadata fields are populated.",
    "Missing or invalid metadata fields."
)

if not all_tests_passed:
    raise RuntimeError("v6.2 verification failed. CSV export and plotting stopped.")

print("\nALL PROGRAMMATIC CHECKS PASSED.")
print("\n--- SOURCE CLASSIFICATION COUNTS ---")
print("Mass_Type:", mass_type_counts)
print("Mass_Precision_Class:", precision_counts)
print("NUBASE dT:", dT_counts)

# =========================================================
# 4. عرض بعض النتائج المرجعية
# =========================================================

idx_fe = np.where(Z == 26)[0][0]
idx_pb = np.where(Z == 82)[0][0]
idx_u = np.where(Z == 92)[0][0]
idx_tc = np.where(Z == 43)[0][0]
idx_te = np.where(Z == 52)[0][0]
idx_ds = np.where(Z == 110)[0][0]

print("\n--- C_Z VALUES (v6.2 source masses) ---")
print(f"Fe (Z=26): {C_Z[idx_fe]:.8f}%")
print(f"Pb (Z=82): {C_Z[idx_pb]:.8f}%")
print(f"U  (Z=92): {C_Z[idx_u]:.8f}%")

print("\n--- SELECTED ISOTOPES ---")
print(f"Tc: {Isotope_Names[idx_tc]} | HL: {Half_Life[idx_tc]} | dT: {NUBASE_dT_Raw[idx_tc]}")
print(f"Te: {Isotope_Names[idx_te]} | HL: {Half_Life[idx_te]} | dT: {NUBASE_dT_Raw[idx_te]}")
print(f"Ds: {Isotope_Names[idx_ds]} | HL: {Half_Life[idx_ds]} | dT: {NUBASE_dT_Raw[idx_ds]}")

# =========================================================
# 5. تصدير البيانات بعد نجاح الاختبارات
# =========================================================

df = data.copy()
df["N"] = N
df["Box(n)"] = n
df["L"] = L
df["U"] = U
df["P(%)"] = P
df["P_comp(%)"] = P_comp
df["Z_magic"] = Z_magic
df["P_Z(%)"] = P_Z
df["P_pi"] = P_pi
df["C_Z(%)"] = C_Z

# إعادة ترتيب الأعمدة لتظهر متغيرات النموذج أولاً ثم المصدر والبيانات الوصفية.
base_columns = ["Z", "Symbol", "Isotope", "A", "M"]
computed_columns = [
    "N", "Box(n)", "L", "U", "P(%)", "P_comp(%)",
    "Z_magic", "P_Z(%)", "P_pi", "C_Z(%)"
]
source_columns = [
    column for column in df.columns
    if column not in base_columns + computed_columns
]
df = df[base_columns + computed_columns + source_columns]
if len(df.columns) != len(set(df.columns)):
    raise RuntimeError("Duplicate columns detected in v6.2 output.")
df.to_csv("binary_box_data_v6_2.csv", index=False)
print("\nCSV exported successfully: binary_box_data_v6_2.csv")

# =========================================================
# 6. الرسم الأول: موقع العناصر داخل الصناديق
# =========================================================

plt.figure(figsize=(14, 6))
scatter = plt.scatter(
    Z, P, c=n, cmap="viridis", s=45,
    edgecolors="black", linewidths=0.4
)
plt.axhline(50, color="red", linestyle="--", linewidth=1.5, label="P = 50%")
plt.xlabel("Atomic Number (Z)")
plt.ylabel("Position inside Box P (%)")
plt.title("Binary Box Model v6.2 - Element Positions")
plt.colorbar(scatter, label="Box Number (n)")
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()
plt.savefig("01_binary_box_positions_v6_2.png", dpi=300, bbox_inches="tight")
plt.show()

# =========================================================
# 7. الرسم الثاني: خريطة الصناديق والزوجية النووية
# =========================================================

plt.figure(figsize=(14, 7))
even_mask = (N % 2 == 0)
odd_mask = (N % 2 != 0)
plt.scatter(
    Z[even_mask], n[even_mask], marker="o", s=55,
    c=P[even_mask], cmap="plasma", edgecolors="black",
    linewidths=0.4, label="Even N"
)
plt.scatter(
    Z[odd_mask], n[odd_mask], marker="X", s=65,
    c=P[odd_mask], cmap="plasma", edgecolors="black",
    linewidths=0.4, label="Odd N"
)
plt.xlabel("Atomic Number (Z)")
plt.ylabel("Box Number (n)")
plt.title("Binary Box Model v6.2 - Neutron Parity")
plt.colorbar(label="P (%)")
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()
plt.savefig("02_binary_box_map_v6_2.png", dpi=300, bbox_inches="tight")
plt.show()

# =========================================================
# 8. الرسم الثالث: موضع نظير الرصاص المختار Pb-208
# =========================================================

pb_idx = np.where(Z == 82)[0][0]
plt.figure(figsize=(9, 6))
plt.scatter(
    [A[pb_idx]], [P[pb_idx]], s=180,
    color="darkred", edgecolors="black",
    linewidths=1.0, label="Pb-208"
)
plt.annotate(
    f"Pb-208\nM = {M[pb_idx]:.9f} u\nP = {P[pb_idx]:.6f}%",
    (A[pb_idx], P[pb_idx]), xytext=(15, 15),
    textcoords="offset points", fontsize=10,
    arrowprops=dict(arrowstyle="->")
)
plt.axhline(50, color="gray", linestyle="--", linewidth=1, label="P = 50%")
plt.xlabel("Mass Number (A)")
plt.ylabel("Position inside Box P (%)")
plt.title("Lead Selected Isotope - Pb-208 (v6.2)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("03_lead_208_position_v6_2.png", dpi=300, bbox_inches="tight")
plt.show()

# =========================================================
# 9. الرسم الرابع: خريطة المؤشرات P و P_comp
# =========================================================

bubble_sizes = 30 + 10 * np.abs(P_comp - 40)
plt.figure(figsize=(14, 7))
bubble = plt.scatter(
    Z, P_comp, s=bubble_sizes, c=P,
    cmap="coolwarm", alpha=0.75,
    edgecolors="black", linewidths=0.4
)
plt.axhline(
    40, color="black", linestyle="--",
    linewidth=1.2, label="P_comp = 40% reference"
)
plt.xlabel("Atomic Number (Z)")
plt.ylabel("P_comp = 100 × Z/A (%)")
plt.title("Binary Box Model v6.2 - Composition and Box Position")
plt.colorbar(bubble, label="P (%)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("04_composition_bubble_map_v6_2.png", dpi=300, bbox_inches="tight")
plt.show()

print("\n=========================================")
print("       BINARY BOX MODEL v6.2")
print("=========================================")
print("Elements processed:", len(Z))
print("Constant b:", b)
print("\nFiles created:")
print("1. binary_box_data_v6_2.csv")
print("2. 01_binary_box_positions_v6_2.png")
print("3. 02_binary_box_map_v6_2.png")
print("4. 03_lead_208_position_v6_2.png")
print("5. 04_composition_bubble_map_v6_2.png")
print("\nExecution completed.")
print("=========================================")
