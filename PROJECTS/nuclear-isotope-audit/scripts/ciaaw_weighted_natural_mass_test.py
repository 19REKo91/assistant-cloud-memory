#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare CIAAW 2024 natural-abundance weighted masses with isotope-level Binary Box positions.

Range-valued abundance compositions are deliberately excluded from the first numeric
comparison; they are inventoried separately rather than replaced by arbitrary midpoints.
"""
from __future__ import annotations
import argparse, math, re, shutil
from io import StringIO
from pathlib import Path
import pandas as pd
from lxml import html as lxml_html

B = 0.01691

def clean(x):
    if pd.isna(x): return ""
    return re.sub(r"\s+", "", str(x)).replace("\xa0", "")

def parse_abundance(s):
    s = clean(s)
    if not s or s == "-": return None, None, "missing"
    if s.startswith("[") or s.endswith("]") or "," in s:
        return None, None, "range"
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(?:\((\d+)\))?", s)
    if not m: return None, None, "unparsed"
    value = float(m.group(1))
    unc_digits = m.group(2)
    unc = None
    if unc_digits is not None:
        decimals = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
        unc = int(unc_digits) * (10.0 ** -decimals)
    return value, unc, "point"

def box(m):
    n = math.floor(math.log2(m / B))
    L = B * (2 ** n)
    U = 2 * L
    P = (m - L) / L * 100.0
    return n, L, U, P

def parse_standard_weight(raw):
    s = clean(raw)
    if not s or s in ("—", "-", "–"):
        return None, None, None, None, "missing"
    interval = re.fullmatch(r"\[([0-9.]+),([0-9.]+)\]", s)
    if interval:
        return None, None, float(interval.group(1)), float(interval.group(2)), "interval"
    m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(?:\(([0-9]+)\))?", s)
    if not m:
        return None, None, None, None, "unparsed"
    value = float(m.group(1))
    decimals = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
    uncertainty = (int(m.group(2)) * 10.0 ** -decimals) if m.group(2) else (0.5 * 10.0 ** -decimals)
    return value, uncertainty, None, None, "point"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ciaaw-html", required=True)
    ap.add_argument("--ame-csv", required=True)
    ap.add_argument("--standard-weights-html", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.ciaaw_html, out/"ciaaw_source.html")
    shutil.copyfile(args.standard_weights_html, out/"ciaaw_standard_atomic_weights_2024.html")

    html = Path(args.ciaaw_html).read_text(encoding="utf-8", errors="replace")
    # CIAAW page HTML omits opening <tr> tags before some rowspan element groups.
    # Restore only those structurally missing row starts before DOM parsing.
    html = re.sub(r"</tr>\s*(?=<td\b[^>]*\browspan\s*=)", "</tr><tr>", html, flags=re.IGNORECASE)
    document = lxml_html.fromstring(html)
    target_table = None
    header_index = None
    header_values = None
    table_rows = []
    for candidate in document.xpath("//table"):
        candidate_rows = candidate.xpath(".//tr")
        for idx, tr in enumerate(candidate_rows):
            cells = tr.xpath("./th|./td")
            vals = [" ".join(x.text_content().split()) for x in cells]
            normalized = [clean(x).lower() for x in vals]
            if ("z" in normalized and "e" in normalized and "element" in normalized
                    and "a" in normalized
                    and any("representativeisotopiccomposition" in x for x in normalized)):
                target_table = candidate
                header_index = idx
                header_values = vals
                table_rows = candidate_rows
                break
        if target_table is not None:
            break
    if target_table is None:
        raise RuntimeError("Could not locate CIAAW 2024 isotope-composition table in HTML.")

    def cell_lines(cell):
        parts = []
        def walk(node):
            if node.text:
                parts.append(node.text)
            for child in node:
                if str(child.tag).lower() == "br":
                    parts.append("\\n")
                else:
                    walk(child)
                if child.tail:
                    parts.append(child.tail)
        walk(cell)
        return [clean(x) for x in "".join(parts).splitlines() if clean(x)]

    # CIAAW groups all isotopes of an element inside multi-line A and abundance
    # cells. Split paired <br>-separated values instead of treating them as rows.
    raw_rows = []
    dom_debug = []
    last_z = last_symbol = last_element = None
    for row_index, tr in enumerate(table_rows[header_index + 1:], start=header_index + 1):
        cells = tr.xpath("./th|./td")
        dom_debug.append({"row_index":row_index,"cell_count":len(cells),"cells":" || ".join(" ".join(x.text_content().split()) for x in cells),"cell_html":" || ".join(lxml_html.tostring(x,encoding="unicode") for x in cells)})
        if not cells:
            continue
        if len(cells) >= 5:
            z_values = cell_lines(cells[0])
            e_values = cell_lines(cells[1])
            element_values = cell_lines(cells[2])
            a_values = cell_lines(cells[3])
            abundance_values = cell_lines(cells[4])
            notes_values = cell_lines(cells[5]) if len(cells) > 5 else []
        elif len(cells) >= 2 and last_z is not None:
            # Continuation rows contain only A and abundance; retain last element.
            z_values, e_values, element_values = [], [], []
            a_values = cell_lines(cells[0])
            abundance_values = cell_lines(cells[1])
            notes_values = cell_lines(cells[2]) if len(cells) > 2 else []
        else:
            continue
        count = max(len(z_values), len(e_values), len(element_values), len(a_values), len(abundance_values))
        for i in range(count):
            if i < len(z_values) and z_values[i].isdigit():
                last_z = z_values[i]
            if i < len(e_values) and re.fullmatch(r"[A-Za-z]{1,3}", e_values[i]):
                last_symbol = e_values[i]
            if i < len(element_values) and element_values[i]:
                last_element = element_values[i]
            if last_z is None or last_symbol is None or last_element is None:
                continue
            a = a_values[i] if i < len(a_values) else ""
            abundance = abundance_values[i] if i < len(abundance_values) else ""
            note = notes_values[0] if notes_values else ""
            if a and abundance:
                raw_rows.append([last_z, last_symbol, last_element, a, abundance, note])
    pd.DataFrame(dom_debug).to_csv(out/"ciaaw_dom_row_diagnostics.csv", index=False)

    if not raw_rows:
        raise RuntimeError("CIAAW parser produced no isotope records.")
    parsed_z = {int(row[0]) for row in raw_rows if str(row[0]).isdigit()}
    missing_z = sorted(set(range(1, 93)) - parsed_z)
    if missing_z:
        raise RuntimeError(f"CIAAW table coverage failure; missing Z values: {missing_z}")
    table = pd.DataFrame(raw_rows, columns=["Z","E","Element","A","Representative isotopic composition","Notes"])
    table.to_csv(out/"ciaaw_raw_parsed_html_table.csv", index=False)
    print(f"CIAAW expanded isotope records={len(table)}; distinct element headers={table['Z'].nunique()}")
    print("CIAAW raw sample head:")
    print(table.head(40).to_string(index=False))
    print("CIAAW raw sample tail:")
    print(table.tail(12).to_string(index=False))

    def find_col(fragment):
        needle = clean(fragment).lower()
        for c in table.columns:
            if needle in clean(c).lower(): return c
        raise RuntimeError(f"Missing CIAAW column containing {fragment!r}: {list(table.columns)}")
    zc, ec, ac, vc = find_col("Z"), find_col("E"), find_col("A"), find_col("Representative isotopic composition")
    ame = pd.read_csv(args.ame_csv)
    required = {"Z", "A", "AME_atomic_mass_u"}
    if not required.issubset(ame.columns):
        raise RuntimeError(f"AME CSV missing required columns: {required - set(ame.columns)}")
    ame = ame.dropna(subset=["Z","A","AME_atomic_mass_u"]).copy()
    ame["Z"] = ame["Z"].astype(int); ame["A"] = ame["A"].astype(int)
    masses = {(int(r.Z),int(r.A)):float(r.AME_atomic_mass_u) for r in ame.itertuples()}

    entries = []
    element_rows = {}
    exclusions = []
    last_z = None
    last_symbol = None
    element_col = find_col("Element")
    for r in table.to_dict("records"):
        element_cell = r.get(element_col)
        z_cell = clean(r.get(zc, ""))
        e_cell = clean(r.get(ec, ""))
        a_cell = clean(r.get(ac, ""))
        abundance_cell = clean(r.get(vc, ""))
        if not pd.isna(element_cell) and clean(element_cell).lower() not in ("", "element") and z_cell.isdigit() and e_cell:
            z = int(z_cell)
            symbol = e_cell
            last_z, last_symbol = z, symbol
            a_text, raw = a_cell, abundance_cell
        elif last_z is not None and pd.isna(element_cell) and z_cell.isdigit() and e_cell:
            # CIAAW HTML uses rowspans; pandas may shift continuation isotope rows
            # into the first two columns. In that case Z-cell is A and E-cell is abundance.
            z, symbol = last_z, last_symbol
            a_text, raw = z_cell, e_cell
        elif last_z is not None and pd.isna(element_cell) and a_cell and abundance_cell:
            z, symbol = last_z, last_symbol
            a_text, raw = a_cell, abundance_cell
        else:
            continue
        a_match = re.search(r"(\d+)", a_text)
        if not a_match:
            continue
        a = int(a_match.group(1))
        value, unc, status = parse_abundance(raw)
        if status == "range":
            element_rows.setdefault(z, {"symbol":symbol,"has_range":False,"has_missing_mass":False,"items":[]})["has_range"] = True
            continue
        if status == "missing":
            continue
        if status != "point":
            exclusions.append({"Z":z,"Symbol":symbol,"A":a,"abundance_raw":raw,"reason":"unparsed_abundance"})
            continue
        mass = masses.get((z,a))
        if mass is None:
            element_rows.setdefault(z, {"symbol":symbol,"has_range":False,"has_missing_mass":False,"items":[]})["has_missing_mass"] = True
            exclusions.append({"Z":z,"Symbol":symbol,"A":a,"abundance_raw":raw,"reason":"AME_mass_missing"})
            continue
        entry={"Z":z,"Symbol":symbol,"A":a,"abundance":value,"abundance_unc":unc,"abundance_raw":raw,"isotope_mass_u":mass}
        entries.append(entry)
        element_rows.setdefault(z, {"symbol":symbol,"has_range":False,"has_missing_mass":False,"items":[]})["items"].append(entry)

    rows=[]
    for z, info in sorted(element_rows.items()):
        items=info["items"]
        if info["has_range"]:
            exclusions.append({"Z":z,"Symbol":info["symbol"],"A":"","abundance_raw":"","reason":"element_has_CIAAW_range_composition_excluded_from_point_estimate_analysis"})
            continue
        if info.get("has_missing_mass", False):
            exclusions.append({"Z":z,"Symbol":info["symbol"],"A":"","abundance_raw":"","reason":"element_has_one_or_more_CIAAW_isotope_masses_missing_from_AME2020"})
            continue
        if not items: continue
        total=sum(x["abundance"] for x in items)
        if total <= 0: raise RuntimeError(f"Non-positive abundance sum for Z={z}")
        normalized=[(x["abundance"]/total) for x in items]
        weighted=sum(w*x["isotope_mass_u"] for w,x in zip(normalized,items))
        major=max(items,key=lambda x:x["abundance"])
        major_mass=major["isotope_mass_u"]
        nw,Lw,Uw,Pw=box(weighted)
        nm,Lm,Um,Pm=box(major_mass)
        rows.append({
            "Z":z,"Symbol":info["symbol"],"isotope_count":len(items),
            "abundance_sum_raw":total,"weighted_natural_mass_u":weighted,
            "weighted_box_n":nw,"weighted_L_u":Lw,"weighted_U_u":Uw,"weighted_P_pct":Pw,
            "most_abundant_isotope":f'{info["symbol"]}-{major["A"]}',
            "most_abundant_abundance":major["abundance"],"most_abundant_mass_u":major_mass,
            "major_box_n":nm,"major_P_pct":Pm,
            "delta_mass_weighted_minus_major_u":weighted-major_mass,
            "same_box_as_major":nw==nm,
            "all_isotope_masses_available":True,
            "abundance_uncertainty_propagated":False
        })
        for x in items:
            n,L,U,P=box(x["isotope_mass_u"])
            x.update({"box_n":n,"L_u":L,"U_u":U,"P_pct":P,"is_most_abundant":x["A"]==major["A"]})
    pd.DataFrame(rows).to_csv(out/"ciaaw_weighted_mass_vs_major_isotope.csv",index=False)
    pd.DataFrame(entries).to_csv(out/"ciaaw_isotope_level_inputs.csv",index=False)
    pd.DataFrame(exclusions).to_csv(out/"ciaaw_exclusions_and_ranges.csv",index=False)

    df=pd.DataFrame(rows)

    # Independent consistency check against CIAAW's 2024 standard atomic weights.
    standard_html = Path(args.standard_weights_html).read_text(encoding="utf-8", errors="replace")
    standard_doc = lxml_html.fromstring(standard_html)
    standard_rows = []
    header_found = False
    for candidate in standard_doc.xpath("//table"):
        candidate_rows = candidate.xpath(".//tr")
        for idx, tr in enumerate(candidate_rows):
            vals = [" ".join(x.text_content().split()) for x in tr.xpath("./th|./td")]
            norm = [clean(x).lower() for x in vals]
            if "z" in norm and "symbol" in norm and "element" in norm and any("standardatomicweight" in x for x in norm):
                header_found = True
                for data_tr in candidate_rows[idx + 1:]:
                    cells = data_tr.xpath("./th|./td")
                    v = [" ".join(x.text_content().split()) for x in cells]
                    if len(v) < 4 or not clean(v[0]).isdigit():
                        continue
                    z = int(clean(v[0]))
                    value, unc, low, high, status = parse_standard_weight(v[3])
                    standard_rows.append({"Z":z,"Symbol":clean(v[1]),"standard_weight_raw":clean(v[3]),
                        "standard_weight_value":value,"standard_weight_uncertainty":unc,
                        "standard_weight_low":low,"standard_weight_high":high,"standard_weight_status":status})
                break
        if header_found:
            break
    if not header_found:
        raise RuntimeError("Could not identify CIAAW 2024 standard atomic weights table.")
    standard_df = pd.DataFrame(standard_rows).drop_duplicates(subset=["Z"], keep="first")
    comparison = df.merge(standard_df, on="Z", how="left", suffixes=("", "_standard"))
    if not comparison["standard_weight_status"].isin(["point","interval"]).all():
        missing = comparison.loc[~comparison["standard_weight_status"].isin(["point","interval"]), ["Z","Symbol","standard_weight_raw","standard_weight_status"]]
        raise RuntimeError(f"Missing/unparsed CIAAW standard weights for analyzed elements: {missing.to_dict('records')}")
    comparison["standard_weight_delta_u"] = comparison["weighted_natural_mass_u"] - comparison["standard_weight_value"]
    comparison["within_standard_weight_band"] = False
    point_mask = comparison["standard_weight_status"] == "point"
    interval_mask = comparison["standard_weight_status"] == "interval"
    comparison.loc[point_mask, "within_standard_weight_band"] = (
        comparison.loc[point_mask, "standard_weight_delta_u"].abs()
        <= comparison.loc[point_mask, "standard_weight_uncertainty"]
    )
    comparison.loc[interval_mask, "within_standard_weight_band"] = (
        (comparison.loc[interval_mask, "weighted_natural_mass_u"] >= comparison.loc[interval_mask, "standard_weight_low"])
        & (comparison.loc[interval_mask, "weighted_natural_mass_u"] <= comparison.loc[interval_mask, "standard_weight_high"])
    )
    comparison.to_csv(out/"ciaaw_weighted_mass_vs_standard_atomic_weight.csv", index=False)

    # Range-valued CIAAW compositions: solve conservative linear bounds subject
    # only to each isotope's published interval and sum(abundances)=1.
    range_groups = {}
    range_missing_mass = []
    for rec in table.to_dict("records"):
        raw = clean(rec.get(vc, ""))
        match = re.fullmatch(r"\[([0-9.]+),([0-9.]+)\]", raw)
        if not match:
            continue
        z_text = clean(rec.get(zc, ""))
        a_text = clean(rec.get(ac, ""))
        symbol = clean(rec.get(ec, ""))
        a_match = re.search(r"(\d+)", a_text)
        if not z_text.isdigit() or not a_match:
            continue
        z, a = int(z_text), int(a_match.group(1))
        mass = masses.get((z, a))
        if mass is None:
            range_missing_mass.append({"Z":z,"Symbol":symbol,"A":a,"reason":"AME_mass_missing"})
            continue
        range_groups.setdefault(z, {"Symbol":symbol,"items":[]})["items"].append({
            "A":a,"low":float(match.group(1)),"high":float(match.group(2)),"mass":mass
        })

    range_rows = []
    for z, info in sorted(range_groups.items()):
        items = info["items"]
        lows = [x["low"] for x in items]
        highs = [x["high"] for x in items]
        low_sum, high_sum = sum(lows), sum(highs)
        if low_sum > 1.0 + 1e-12 or high_sum < 1.0 - 1e-12:
            range_rows.append({"Z":z,"Symbol":info["Symbol"],"isotope_count":len(items),
                "sum_lower_bounds":low_sum,"sum_upper_bounds":high_sum,"status":"infeasible_bounds"})
            continue

        def extremal_mass(order):
            fractions = lows.copy()
            remaining = max(0.0, 1.0 - low_sum)
            for idx in order:
                capacity = highs[idx] - lows[idx]
                add = min(remaining, capacity)
                fractions[idx] += add
                remaining -= add
            if remaining > 1e-10:
                raise RuntimeError(f"Could not satisfy abundance sum for Z={z}; residual={remaining}")
            return sum(frac * item["mass"] for frac, item in zip(fractions, items))

        mass_min = extremal_mass(sorted(range(len(items)), key=lambda i: items[i]["mass"]))
        mass_max = extremal_mass(sorted(range(len(items)), key=lambda i: items[i]["mass"], reverse=True))
        n_min, L_min, U_min, P_min = box(mass_min)
        n_max, L_max, U_max, P_max = box(mass_max)
        guaranteed_major = None
        for i, item in enumerate(items):
            other_upper = max((x["high"] for j, x in enumerate(items) if j != i), default=-1.0)
            if item["low"] > other_upper:
                guaranteed_major = item
                break
        major_box_n = box(guaranteed_major["mass"])[0] if guaranteed_major else None
        range_rows.append({
            "Z":z,"Symbol":info["Symbol"],"isotope_count":len(items),
            "sum_lower_bounds":low_sum,"sum_upper_bounds":high_sum,
            "weighted_mass_min_u":mass_min,"weighted_mass_max_u":mass_max,
            "box_n_min":n_min,"box_n_max":n_max,"box_stable":n_min==n_max,
            "P_at_min_pct":P_min,"P_at_max_pct":P_max,
            "guaranteed_most_abundant_isotope":f'{info["Symbol"]}-{guaranteed_major["A"]}' if guaranteed_major else "",
            "guaranteed_major_box_n":major_box_n,
            "min_box_matches_guaranteed_major":(n_min==major_box_n) if major_box_n is not None else None,
            "max_box_matches_guaranteed_major":(n_max==major_box_n) if major_box_n is not None else None,
            "status":"ok"
        })
    range_df = pd.DataFrame(range_rows)
    range_df.to_csv(out/"ciaaw_range_composition_box_sensitivity.csv", index=False)
    pd.DataFrame(range_missing_mass).to_csv(out/"ciaaw_range_composition_missing_masses.csv", index=False)

    # Focused Ga uncertainty propagation: for a two-isotope composition whose
    # fractions sum to one, the abundance errors are perfectly anticorrelated.
    ga_items = sorted([x for x in entries if x["Z"] == 31], key=lambda x: x["A"])
    ga_uncertainty_rows = []
    if len(ga_items) == 2 and all(x["abundance_unc"] is not None for x in ga_items):
        p1, p2 = ga_items[0]["abundance"], ga_items[1]["abundance"]
        u1, u2 = ga_items[0]["abundance_unc"], ga_items[1]["abundance_unc"]
        if abs((p1+p2)-1.0) > 1e-10 or abs(u1-u2) > 1e-12:
            raise RuntimeError("Ga two-isotope uncertainty assumptions are not satisfied.")
        ga_mass = p1*ga_items[0]["isotope_mass_u"] + p2*ga_items[1]["isotope_mass_u"]
        ga_u_mass = abs(ga_items[1]["isotope_mass_u"]-ga_items[0]["isotope_mass_u"])*u1
        ga_n, ga_L, ga_U, ga_P = box(ga_mass)
        ga_lower_1s, ga_upper_1s = ga_mass-ga_u_mass, ga_mass+ga_u_mass
        ga_lower_95, ga_upper_95 = ga_mass-1.96*ga_u_mass, ga_mass+1.96*ga_u_mass
        ga_uncertainty_rows.append({
            "Z":31,"Symbol":"Ga","isotope_1":"Ga-" + str(ga_items[0]["A"]),
            "isotope_2":"Ga-" + str(ga_items[1]["A"]),
            "abundance_1":p1,"abundance_2":p2,"abundance_standard_uncertainty":u1,
            "weighted_mass_u":ga_mass,"weighted_mass_standard_uncertainty_u":ga_u_mass,
            "weighted_mass_1sigma_low_u":ga_lower_1s,"weighted_mass_1sigma_high_u":ga_upper_1s,
            "weighted_mass_approx_95_low_u":ga_lower_95,"weighted_mass_approx_95_high_u":ga_upper_95,
            "box_n":ga_n,"box_lower_boundary_u":ga_L,"distance_to_boundary_u":ga_mass-ga_L,
            "boundary_distance_in_sigma":(ga_mass-ga_L)/ga_u_mass,
            "box_unchanged_at_1sigma":box(ga_lower_1s)[0]==ga_n and box(ga_upper_1s)[0]==ga_n,
            "box_unchanged_at_approx_95":box(ga_lower_95)[0]==ga_n and box(ga_upper_95)[0]==ga_n
        })
    ga_uncertainty_df = pd.DataFrame(ga_uncertainty_rows)
    ga_uncertainty_df.to_csv(out/"ga_weighted_mass_abundance_uncertainty_check.csv", index=False)

    # Conservative component-wise ±1 standard-uncertainty envelope for all
    # point-valued multi-isotope elements with a reported uncertainty per isotope.
    point_uncertainty_rows = []
    for z, info in sorted(element_rows.items()):
        items = info["items"]
        if info["has_range"] or info.get("has_missing_mass", False) or len(items) < 2:
            continue
        if any(x["abundance_unc"] is None for x in items):
            continue
        lows = [max(0.0, x["abundance"]-x["abundance_unc"]) for x in items]
        highs = [min(1.0, x["abundance"]+x["abundance_unc"]) for x in items]
        low_sum, high_sum = sum(lows), sum(highs)
        if low_sum > 1.0+1e-12 or high_sum < 1.0-1e-12:
            point_uncertainty_rows.append({"Z":z,"Symbol":info["symbol"],"isotope_count":len(items),
                "sum_lower_bounds":low_sum,"sum_upper_bounds":high_sum,"status":"infeasible_bounds"})
            continue

        def point_extremal_mass(order):
            fractions = lows.copy()
            remaining = max(0.0, 1.0-low_sum)
            for idx in order:
                add = min(remaining, highs[idx]-lows[idx])
                fractions[idx] += add
                remaining -= add
            if remaining > 1e-10:
                raise RuntimeError(f"Could not satisfy ±1σ abundance envelope for Z={z}")
            return sum(frac*item["isotope_mass_u"] for frac,item in zip(fractions,items))

        min_mass = point_extremal_mass(sorted(range(len(items)),key=lambda i:items[i]["isotope_mass_u"]))
        max_mass = point_extremal_mass(sorted(range(len(items)),key=lambda i:items[i]["isotope_mass_u"],reverse=True))
        n_min,_,_,p_min = box(min_mass)
        n_max,_,_,p_max = box(max_mass)
        base = df.loc[df["Z"]==z].iloc[0]
        point_uncertainty_rows.append({
            "Z":z,"Symbol":info["symbol"],"isotope_count":len(items),
            "sum_lower_bounds":low_sum,"sum_upper_bounds":high_sum,
            "weighted_mass_min_u":min_mass,"weighted_mass_max_u":max_mass,
            "box_n_min":n_min,"box_n_max":n_max,"box_stable":n_min==n_max,
            "base_weighted_box_n":int(base["weighted_box_n"]),
            "P_at_min_pct":p_min,"P_at_max_pct":p_max,"status":"ok"
        })
    point_uncertainty_df = pd.DataFrame(point_uncertainty_rows)
    point_uncertainty_df.to_csv(out/"ciaaw_point_abundance_1sigma_envelope_box_sensitivity.csv",index=False)

    lines=[
      "# CIAAW 2024 weighted natural mass vs isotope-level Binary Box comparison",
      "",
      f"- b = {B} u; original box equations unchanged.",
      "- Isotope masses are AME2020 atomic masses from the repository AME CSV.",
      "- CIAAW abundance point values are normalized within each element before weighting.",
      "- CIAAW range-valued compositions are excluded from the numerical weighted-mass sample; no arbitrary midpoint is used.",
      "- CIAAW abundance uncertainties are retained; a focused uncertainty propagation is performed for Ga's two-isotope composition. Full covariance-aware propagation for all 70 point-valued compositions remains open.",
      "- Elements lacking CIAAW abundance entries are not assigned synthetic abundances.",
      "",
      "## Results",
      f"- CIAAW isotope records parsed after HTML repair: {len(table)} across {table['Z'].nunique()} elements.",
      f"- Distinct CIAAW elements with usable point-valued compositions: {df['Z'].nunique()}.",
      f"- Elements with point-valued compositions and complete AME isotope masses: {len(df)}.",
      f"- Elements with weighted mass in same binary box as most-abundant isotope: {int(df['same_box_as_major'].sum()) if len(df) else 0}.",
      f"- Elements with different box number: {int((~df['same_box_as_major']).sum()) if len(df) else 0}.",
      f"- Elements checked against CIAAW 2024 standard atomic weights: {int(comparison['standard_weight_status'].isin(['point','interval']).sum())}.",
      f"- Weighted masses within CIAAW standard-weight uncertainty/interval: {int(comparison['within_standard_weight_band'].sum())}.",
      f"- Elements excluded due to CIAAW range compositions: {sum(1 for x in exclusions if x['reason'].startswith('element_has_CIAAW_range'))}.",
      f"- Other excluded isotope rows: {sum(1 for x in exclusions if not x['reason'].startswith('element_has_CIAAW_range'))}.",
      f"- Range-valued elements with feasible mass envelopes: {int((range_df['status']=='ok').sum()) if len(range_df) else 0}.",
      f"- Range-valued elements whose feasible mass envelope crosses a box boundary: {int((~range_df.loc[range_df['status']=='ok','box_stable']).sum()) if len(range_df) else 0}.",
      f"- Ga abundance-uncertainty propagation: {'completed' if len(ga_uncertainty_df)==1 else 'not available'}.",
      f"- Point-valued elements with all isotope uncertainties tested in a ±1σ envelope: {int((point_uncertainty_df['status']=='ok').sum()) if len(point_uncertainty_df) else 0}.",
      f"- Point-valued ±1σ envelopes crossing a box boundary: {int((~point_uncertainty_df.loc[point_uncertainty_df['status']=='ok','box_stable']).sum()) if len(point_uncertainty_df) else 0}.",
      "",
      "## Interpretation limits",
      "This is a descriptive sensitivity comparison of two mass representations, not a test that the weighted mass is a physical isotope or a new nuclear state. A different box assignment, if present, reflects the weighted average crossing a mathematical boundary. It does not by itself establish a nuclear mechanism.",
      "",
      "CIAAW source: https://www.ciaaw.org/isotopic-abundances.htm (Isotopic Compositions of the Elements 2024).",
      "AME source: AME2020 mass_1.mas20.txt, via the repository parsed AME table."
    ]
    (out/"report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines))
    if len(df)==0: raise RuntimeError("No eligible elements were analyzed.")
    if not (df["weighted_natural_mass_u"] >= df["weighted_L_u"]).all() or not (df["weighted_natural_mass_u"] < df["weighted_U_u"]).all():
        raise RuntimeError("Binary box invariant failed for a weighted natural mass.")
    if not df["abundance_sum_raw"].between(0.98, 1.02).all():
        raise RuntimeError("A point-valued CIAAW composition has an abundance sum outside 0.98–1.02.")
    print(f"PASS: {len(df)} weighted-mass rows; all L <= M < U; outputs in {out}")

if __name__=="__main__":
    main()
