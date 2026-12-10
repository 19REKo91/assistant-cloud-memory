#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Binary Box NUBASE2020 audit v3.1. Standard library only."""

import csv
import math
import os
import re
import traceback
from urllib.request import urlopen

INPUT_FILE = os.environ.get(
    "BINARY_BOX_NUBASE_INPUT",
    "/storage/emulated/0/Download/nubase_4.mas20 (1).txt"
)
OUTPUT_DIR = os.environ.get(
    "BINARY_BOX_OUTPUT_DIR",
    "/storage/emulated/0/Download/binary_box_v3_1_output"
)
B = 0.01691
KEV_PER_U = 931494.10242

SELECTION_URL = (
    "https://raw.githubusercontent.com/19REKo91/assistant-cloud-memory/"
    "main/PROJECTS/nuclear-isotope-audit/outputs/"
    "v6_2_selected_isotopes_AME2020_source_audit.csv"
)

ELEMENTS = [
    "n","H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al",
    "Si","P","S","Cl","Ar","K","Ca","Sc","Ti","V","Cr","Mn","Fe","Co",
    "Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Y","Zr",
    "Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","I",
    "Xe","Cs","Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy",
    "Ho","Er","Tm","Yb","Lu","Hf","Ta","W","Re","Os","Ir","Pt","Au",
    "Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa","U",
    "Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db",
    "Sg","Bh","Hs","Mt","Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"
]

COLUMNS = [
    "Source_Line","A","Z","N","Symbol","Nuclide","State_Index","Suffix",
    "State_Type","Mass_Excess_Raw","Mass_Excess_keV",
    "Mass_Uncertainty_Raw","Mass_Uncertainty_keV","Mass_Status",
    "Atomic_Mass_u","Box_n","L_u","U_u","P_percent",
    "Half_Life_Raw","Half_Life_Unit","Half_Life_Seconds",
    "Half_Life_Status","Half_Life_Qualifier","Spin_Parity",
    "Decay_Modes","Raw_Line"
]


def number(raw):
    s = (raw or "").strip()
    if not s or "*" in s:
        return None, False, bool("*" in s)
    estimated = "#" in s
    s = s.replace("#", "").replace(",", "").strip()
    match = re.search(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?", s)
    if not match:
        return None, estimated, False
    try:
        return float(match.group(0)), estimated, False
    except ValueError:
        return None, estimated, False


def box_position(mass):
    n = math.floor(math.log2(mass / B))
    low = B * (2 ** n)
    high = 2.0 * low
    if not (low <= mass < high):
        raise ValueError("Box boundary invariant failed")
    return n, low, high, 100.0 * (mass - low) / low


def half_life(raw, unit):
    value = (raw or "").strip()
    unit = (unit or "").strip()
    low = value.lower()

    if not value:
        return None, "MISSING", ""
    if low == "stbl":
        return None, "STABLE", ""
    if "p-unst" in low:
        return None, "PARTICLE_UNSTABLE", ""

    qualifier = value[0] if value[0] in "<>~" else ""
    estimated = "#" in value
    clean = value.replace("#", "").lstrip("<>~").strip()
    match = re.search(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?", clean)
    if not match:
        return None, "UNPARSED", qualifier

    factors = {
        "ys":1e-24, "zs":1e-21, "as":1e-18, "fs":1e-15,
        "ps":1e-12, "ns":1e-9, "us":1e-6, "µs":1e-6,
        "ms":1e-3, "s":1.0, "m":60.0, "h":3600.0,
        "d":86400.0, "y":31557600.0, "ky":3.15576e10,
        "My":3.15576e13, "Gy":3.15576e16, "Ty":3.15576e19
    }
    factor = factors.get(unit)
    if factor is None:
        return None, "UNKNOWN_UNIT", qualifier

    seconds = float(match.group(0)) * factor
    if estimated:
        status = "ESTIMATED"
    elif qualifier:
        status = "QUALIFIED"
    else:
        status = "NUMERIC_REPORTED"
    return seconds, status, qualifier


def classify_state(index, suffix):
    suffix = (suffix or "").strip().lower()
    if index == 0 and not suffix:
        return "GROUND"
    if index in (8, 9) or suffix in ("i", "j"):
        return "IAS"
    if index in (1, 2) or suffix in ("m", "n"):
        return "ISOMER"
    if index in (3, 4, 5, 6) or suffix in ("p", "q", "r", "x"):
        return "LEVEL_OR_RESONANCE"
    return "OTHER_NON_GROUND"


def parse_record(raw, line_no):
    if not re.match(r"^\d{3}\s+\d{4}\s+", raw):
        return None, "NOT_A_RECORD"

    # NUBASE fixed-width records may omit optional trailing columns.
    # The required mass fields end at column 42; pad optional fields only.
    if len(raw) < 42:
        return None, "SHORT_CORE_RECORD"
    padded = raw.ljust(209)

    try:
        a_text = padded[0:3].strip()
        code = padded[4:8].strip()
        if not a_text.isdigit() or len(code) != 4 or not code.isdigit():
            return None, "INVALID_A_OR_STATE_CODE"

        a = int(a_text)
        z = int(code[:3])
        index = int(code[3])
        if not (0 <= z <= 118) or a < max(1, z):
            return None, "INVALID_Z_A"

        symbol_field = padded[11:16].strip()
        if z == 0:
            symbol = "n"
        else:
            found = re.search(r"\d*([A-Z][a-z]?)", symbol_field)
            symbol = found.group(1) if found else ""
            if not symbol:
                return None, "MISSING_ELEMENT_SYMBOL"

        suffix = padded[16:17].strip()
        me_raw = padded[18:31].strip()
        dme_raw = padded[31:42].strip()
        me, me_est, me_noncalc = number(me_raw)
        dme, _, dme_noncalc = number(dme_raw)

        if me is None:
            mass = None
            n_box = low = high = p = ""
            if me_noncalc:
                mass_status = "NONCALCULABLE"
            elif me_raw:
                mass_status = "UNPARSED"
            else:
                mass_status = "MISSING"
        else:
            mass = a + me / KEV_PER_U
            n_box, low, high, p = box_position(mass)
            mass_status = "ESTIMATED" if me_est else "REPORTED_UNFLAGGED"

        hl_raw = padded[69:78].strip()
        hl_unit = padded[78:80].strip()
        hl_seconds, hl_status, hl_qualifier = half_life(hl_raw, hl_unit)

        return {
            "Source_Line":line_no, "A":a, "Z":z, "N":a-z,
            "Symbol":symbol, "Nuclide":symbol + "-" + str(a),
            "State_Index":index, "Suffix":suffix,
            "State_Type":classify_state(index, suffix),
            "Mass_Excess_Raw":me_raw, "Mass_Excess_keV":me if me is not None else "",
            "Mass_Uncertainty_Raw":dme_raw,
            "Mass_Uncertainty_keV":dme if dme is not None else "",
            "Mass_Status":mass_status, "Atomic_Mass_u":mass if mass is not None else "",
            "Box_n":n_box, "L_u":low, "U_u":high, "P_percent":p,
            "Half_Life_Raw":hl_raw, "Half_Life_Unit":hl_unit,
            "Half_Life_Seconds":hl_seconds if hl_seconds is not None else "",
            "Half_Life_Status":hl_status, "Half_Life_Qualifier":hl_qualifier,
            "Spin_Parity":padded[88:102].strip(),
            "Decay_Modes":padded[119:209].strip(),
            "Raw_Line":raw
        }, ""

    except Exception as exc:
        return None, "PARSER_EXCEPTION: " + repr(exc)


def write_csv(path, rows, columns):
    with open(path, "w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def load_selection():
    with urlopen(SELECTION_URL, timeout=40) as response:
        text = response.read().decode("utf-8-sig")
    return list(csv.DictReader(text.splitlines()))


def self_test():
    n, low, high, p = box_position(B * (2 ** 11))
    assert n == 11 and abs(p) < 1e-10
    n2, _, _, _ = box_position(B * (2 ** 12))
    assert n2 == 12
    seconds, status, _ = half_life("609.8", "s")
    assert seconds == 609.8 and status == "NUMERIC_REPORTED"

    # Regression tests: valid NUBASE records shorter than column 88.
    row, error = parse_record(
        "060 0318   60Ga i -37050#       210#       2540#        50#                 ",
        845
    )
    assert row is not None and error == ""
    assert row["State_Type"] == "IAS" and row["Mass_Status"] == "ESTIMATED"

    row, error = parse_record(
        "178 0794   178Auq -21938         24         365         21       AD               ",
        3955
    )
    assert row is not None and error == ""
    assert row["State_Type"] == "LEVEL_OR_RESONANCE"


def calculate_cz(rows):
    valid = [r for r in rows if isinstance(r.get("Atomic_Mass_u"), (int, float))]
    if not valid:
        return "", 0, 0.0
    numerator = sum(r["U_u"] - r["Atomic_Mass_u"] for r in valid)
    denominator = sum(r["Atomic_Mass_u"] for r in valid)
    return 100.0 * numerator / denominator, len(valid), denominator


def run():
    self_test()
    if not os.path.isfile(INPUT_FILE):
        raise FileNotFoundError("NUBASE file not found: " + INPUT_FILE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    records, rejected = [], []
    candidate_count = comment_count = blank_count = 0
    short_optional_records = 0

    with open(INPUT_FILE, "r", encoding="utf-8", errors="replace") as stream:
        for line_no, line in enumerate(stream, 1):
            raw = line.rstrip("\r\n")
            if not raw.strip():
                blank_count += 1
                continue
            if raw.lstrip().startswith("#"):
                comment_count += 1
                continue
            if re.match(r"^\d{3}\s+\d{4}\s+", raw):
                candidate_count += 1
                if len(raw) < 88:
                    short_optional_records += 1
                row, error = parse_record(raw, line_no)
                if row is None:
                    rejected.append({
                        "Source_Line":line_no, "Reason":error, "Raw_Line":raw
                    })
                else:
                    records.append(row)

    ground = [r for r in records if r["State_Type"] == "GROUND"]
    non_ground = [r for r in records if r["State_Type"] != "GROUND"]
    copper = sorted(
        [r for r in ground if r["Z"] == 29],
        key=lambda r: r["A"]
    )

    copper_counts = {}
    for row in copper:
        if row["Box_n"] == "":
            continue
        copper_counts.setdefault(row["Box_n"], []).append(row)

    copper_summary = []
    for n in sorted(copper_counts):
        group = copper_counts[n]
        copper_summary.append({
            "Box_n":n, "L_u":group[0]["L_u"], "U_u":group[0]["U_u"],
            "Count":len(group),
            "Mass_Numbers":",".join(str(x["A"]) for x in group),
            "Nuclides":",".join(x["Nuclide"] for x in group),
            "Estimated_Mass_Count":sum(x["Mass_Status"] == "ESTIMATED" for x in group),
            "Unflagged_Mass_Count":sum(x["Mass_Status"] == "REPORTED_UNFLAGGED" for x in group)
        })

    selected_rows = []
    cz_records = []
    selection_error = ""
    by_key = {}
    duplicate_ground_keys = set()
    for row in ground:
        key = (row["Z"], row["A"])
        if key in by_key:
            duplicate_ground_keys.add(key)
        else:
            by_key[key] = row

    try:
        selection = load_selection()
        for item in selection:
            z, a = int(item["Z"]), int(item["A"])
            key = (z, a)
            source = by_key.get(key)
            if key in duplicate_ground_keys:
                status = "DUPLICATE_NUBASE_GROUND_STATE_KEY"
            elif source is None or source["Atomic_Mass_u"] == "":
                status = "NOT_FOUND_WITH_NUMERIC_NUBASE_MASS"
            else:
                status = "MATCHED"
            if status != "MATCHED":
                selected_rows.append({
                    "Z":z, "Symbol":item.get("Symbol",""), "A":a,
                    "Isotope":item.get("Isotope",""),
                    "Selection_Status":status
                })
                continue

            selected_rows.append({
                "Z":z, "Symbol":source["Symbol"], "A":a,
                "Isotope":source["Nuclide"],
                "Selection_Status":"MATCHED",
                "Selection_Snapshot":"v6_2_selected_isotopes_AME2020_source_audit.csv",
                "AME2020_Mass_u":item.get("AME2020_Mass_u",""),
                "NUBASE_Mass_u":source["Atomic_Mass_u"],
                "Mass_Difference_NUBASE_minus_AME_u":
                    float(source["Atomic_Mass_u"]) - float(item["AME2020_Mass_u"]),
                "NUBASE_Mass_Status":source["Mass_Status"],
                "Box_n":source["Box_n"], "L_u":source["L_u"],
                "U_u":source["U_u"], "P_percent":source["P_percent"],
                "Source_Line":source["Source_Line"]
            })
            cz_records.append(source)

    except Exception as exc:
        selection_error = repr(exc)

    cz_all, cz_count, cz_mass_sum = calculate_cz(cz_records)
    cz_unflagged_records = [
        r for r in cz_records if r["Mass_Status"] == "REPORTED_UNFLAGGED"
    ]
    cz_unflagged, cz_unflagged_count, cz_unflagged_mass_sum = calculate_cz(
        cz_unflagged_records
    )

    write_csv(os.path.join(OUTPUT_DIR, "nubase_all_records_v3_1.csv"), records, COLUMNS)
    write_csv(os.path.join(OUTPUT_DIR, "nubase_ground_states_v3_1.csv"), ground, COLUMNS)
    write_csv(os.path.join(OUTPUT_DIR, "nubase_non_ground_states_v3_1.csv"), non_ground, COLUMNS)
    write_csv(os.path.join(OUTPUT_DIR, "nubase_rejected_records_v3_1.csv"),
              rejected, ["Source_Line","Reason","Raw_Line"])
    write_csv(
        os.path.join(OUTPUT_DIR, "nubase_duplicate_ground_state_keys_v3_1.csv"),
        [{"Z":z, "A":a} for z, a in sorted(duplicate_ground_keys)],
        ["Z", "A"]
    )
    write_csv(os.path.join(OUTPUT_DIR, "copper_ground_states_v3_1.csv"), copper, COLUMNS)
    write_csv(os.path.join(OUTPUT_DIR, "copper_isotope_counts_by_box_v3_1.csv"),
              copper_summary, [
                  "Box_n","L_u","U_u","Count","Mass_Numbers","Nuclides",
                  "Estimated_Mass_Count","Unflagged_Mass_Count"
              ])
    write_csv(os.path.join(OUTPUT_DIR, "selected_per_element_v3_1.csv"),
              selected_rows, [
                  "Z","Symbol","A","Isotope","Selection_Status","Selection_Snapshot",
                  "AME2020_Mass_u","NUBASE_Mass_u",
                  "Mass_Difference_NUBASE_minus_AME_u","NUBASE_Mass_Status",
                  "Box_n","L_u","U_u","P_percent","Source_Line"
              ])

    report = [
        "BINARY BOX — NUBASE2020 AUDIT v3.1",
        "=" * 48,
        "Input: " + INPUT_FILE,
        "b = " + str(B) + " u",
        "KEV_PER_U = " + str(KEV_PER_U),
        "",
        "SOURCE ACCOUNTING",
        "Candidate record lines: " + str(candidate_count),
        "Parsed records: " + str(len(records)),
        "Rejected candidate lines: " + str(len(rejected)),
        "Short records with omitted optional trailing columns: " + str(short_optional_records),
        "Duplicate ground-state (Z,A) keys: " + str(len(duplicate_ground_keys)),
        "Comment lines: " + str(comment_count),
        "Blank lines: " + str(blank_count),
        "Ground-state records: " + str(len(ground)),
        "Non-ground-state records: " + str(len(non_ground)),
        "Z=0 records: " + str(sum(r["Z"] == 0 for r in records)),
        "",
        "COPPER",
        "Ground-state records: " + str(len(copper))
    ]
    for row in copper_summary:
        report.append(
            "Box " + str(row["Box_n"]) + ": " + str(row["Count"])
            + " isotopes; A=" + row["Mass_Numbers"]
        )

    report += [
        "",
        "SELECTED-ISOTOPE C_Z",
        "Selection input: v6.2 AME2020 source-audit table",
        "Matched selected records: " + str(cz_count),
        "C_Z including estimated NUBASE masses (%): " + str(cz_all),
        "Unflagged-mass records: " + str(cz_unflagged_count),
        "C_Z using unflagged masses only (%): " + str(cz_unflagged),
        "Selection load error: " + (selection_error or "None"),
        "",
        "EQUATIONS",
        "n=floor(log2(M/b)); L=b*2^n; U=2L",
        "P=(M-L)/L*100",
        "C_Z=100*sum(U-M)/sum(M)",
        "",
        "LIMITATIONS",
        "Unflagged means no # marker in the NUBASE mass-excess field; it is not a claim of direct measurement.",
        "The selected-isotope list is the committed v6.2 source-audit snapshot, not a new CIAAW extraction.",
        "C_Z is geometric aggregation, not a physical binding-energy deficit.",
        "No predictions are generated by this audit.",
        "Short records are right-padded for optional fields; Raw_Line preserves the source text.",
        "Review every rejected line before calling the extraction complete."
    ]
    with open(os.path.join(OUTPUT_DIR, "run_report_v3_1.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")

    print("\n".join(report))
    print("\nOUTPUT: " + OUTPUT_DIR)


if __name__ == "__main__":
    try:
        run()
    except Exception:
        traceback.print_exc()
    if os.environ.get("BINARY_BOX_PAUSE", "1") == "1":
        try:
            input("\nPress Enter to close...")
        except EOFError:
            pass
