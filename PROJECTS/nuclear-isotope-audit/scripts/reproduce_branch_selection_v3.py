#!/usr/bin/env python3
"""Independent NUBASE2020 branch-selection reparser (experimental v3).

Reads the fixed-width NUBASE2020 source and compares a fresh parse against the
published v2 branch-selection CSV. It never edits the v2 source or outputs.
Standard library only.
"""
from __future__ import annotations
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ELEMENTS = [
    "", "H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al","Si","P","S","Cl","Ar","K",
    "Ca","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb",
    "Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","I","Xe","Cs",
    "Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu","Hf","Ta",
    "W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa",
    "U","Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db","Sg","Bh","Hs","Mt",
    "Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"
]
Z_BY_SYMBOL = {s:z for z,s in enumerate(ELEMENTS) if s}
NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
TOL = 1e-9

def parse_fixed(line, line_no):
    if not re.match(r"^\d{3}\s+\d{4}\s+\S+", line):
        return None
    a = int(line[0:3])
    zzi = line[4:8]
    z, isomer = int(zzi[:3]), int(zzi[3])
    name = line[11:16].strip()
    if isomer != 0:
        return None
    if len(line) < 31:
        raise ValueError(f"short ground-state row at source line {line_no}")
    me = float(line[18:31].replace("#","").strip())
    hl = line[69:78].strip() if len(line) >= 78 else ""
    br = line[119:209].strip() if len(line) > 119 else ""
    return {"A":a,"Z":z,"name":name,"line":line_no,"half_life":hl,
            "raw":br,"stable":hl=="stbl"}

def split_tokens(raw):
    out=[]
    for token in raw.split(";"):
        token=token.strip()
        if not token or token.startswith("IS="):
            continue
        # NUBASE occasionally writes adjacent unobserved modes in one field.
        if "?" in token and not re.search(r"[=<>~]\s*\?", token):
            matches=re.findall(r"([A-Za-z0-9+]+)\s+\?", token)
            if len(matches)>1:
                out.extend((m,"?","") for m in matches)
                continue
        m=re.match(r"^(.*?)([=<>~])\s*(.*)$", token)
        if m:
            channel, op, payload=m.group(1).strip(),m.group(2),m.group(3).strip()
            if payload=="?":
                op="=?"
            out.append((channel,op,payload))
            continue
        m=re.match(r"^(.*?)\s+\?$", token)
        if m:
            out.append((m.group(1).strip(),"?",""))
        else:
            # Preserve any token not understood as a blocking/unparsed item.
            out.append((token,"UNPARSED",""))
    return out

def parse_payload(op, payload):
    if op in ("?","=?","UNPARSED"):
        return None
    clean=payload.split("[",1)[0].replace("#","").strip()
    m=re.match(rf"^({NUM})(.*)$",clean)
    if not m:
        return None
    value=float(m.group(1))
    rest=m.group(2).strip()
    lo=hi=value
    has_unc=False
    if rest:
        asym=re.match(rf"^\+({NUM})-({NUM})$",rest)
        if asym:
            plus,minus=float(asym.group(1)),float(asym.group(2))
            lo=value-minus; hi=value+plus; has_unc=True
        else:
            um=re.match(rf"^({NUM})$",rest)
            if um:
                err_text=um.group(1)
                err=abs(float(err_text))
                # NUBASE uncertainty integers refer to the last digits of the
                # displayed central value; decimal uncertainties are explicit.
                if re.fullmatch(r"\d+",err_text):
                    vm=re.match(r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:[eE]([+-]?\d+))?$",m.group(1))
                    mantissa=vm.group(1) if vm else m.group(1)
                    exponent=int(vm.group(2) or 0) if vm else 0
                    decimals=len(mantissa.split(".",1)[1]) if "." in mantissa else 0
                    err *= 10.0 ** (exponent-decimals)
                lo=value-err; hi=value+err; has_unc=True
    if op=="<":
        value=0.0
        lo,hi=0.0,float(m.group(1))
    elif op==">":
        lo,hi=value,100.0
    lo=min(100.0,max(0.0,lo)); hi=min(100.0,max(0.0,hi))
    return {"v":value,"lo":lo,"hi":hi,"unc":has_unc,
            "op":op,"bound":op in ("<",">"),"approx":op=="~"}

def particle_delta(p):
    if p=="A": return (4,2)
    if p=="n": return (1,0)
    if p=="p": return (1,1)
    if p=="d": return (2,1)
    if p=="t": return (3,1)
    if p=="3He": return (3,2)
    if p=="3H": return (3,1)
    msmall=re.fullmatch(r"(\d+)(n|p)",p)
    if msmall:
        count=int(msmall.group(1))
        return (count, 0 if msmall.group(2)=="n" else count)
    m=re.fullmatch(r"(\d+)([A-Z][a-z]?)",p)
    if m:
        aa=int(m.group(1)); zz=Z_BY_SYMBOL.get(m.group(2))
        if zz is not None: return aa,zz
    return None

def outcome(channel, a, z):
    if channel=="SF": return "TERM:SF"
    if channel in ("B-SF","B+SF"): return "TERM:"+channel
    if channel=="B-": return (a,z+1)
    if channel in ("B+","EC","e+","EC+B+"): return (a,z-1)
    if channel=="2B-": return (a,z+2)
    if channel=="2B+": return (a,z-2)
    if channel.startswith("B-") and channel!="B-SF":
        p=channel[2:]
        if p=="SF": return "TERM:SF"
        d=particle_delta(p)
        if d: return (a-d[0],z+1-d[1])
    if channel.startswith("B+") and channel!="B+SF":
        p=channel[2:]
        if p=="SF": return "TERM:SF"
        if p=="pA": return (a-5,z-4)
        d=particle_delta(p)
        if d: return (a-d[0],z-1-d[1])
    d=particle_delta(channel)
    if d: return (a-d[0],z-d[1])
    # Two-fragment emission has no unique residual daughter.
    if "+" in channel and particle_delta(channel.split("+",1)[0]):
        return "TERM:CLUSTER:"+channel
    return None

def combine(items):
    # Add intensities for multiple physical routes to the same residual nuclide.
    groups={}
    for item in items:
        key=item["outcome"]
        if key not in groups:
            groups[key]=dict(item)
        else:
            g=groups[key]
            g["v"]+=item["v"]
            g["lo"]+=item["lo"]
            g["hi"]+=item["hi"]
            g["unc"]=g["unc"] or item["unc"]
            g["bound"]=g["bound"] or item["bound"]
            g["approx"]=g["approx"] or item["approx"]
            g.setdefault("channels", [g["channel"]]).append(item["channel"])
    return list(groups.values())

def parse_record(rec):
    parsed=[]
    flags=set()
    if "IS=" in rec["raw"]: flags.add("IS")
    unknown=[]
    unparsed=[]
    for channel,op,payload in split_tokens(rec["raw"]):
        if "[gs=" in payload:
            gs=re.search(r"\[gs=([0-9.]+),m=([0-9.]+)\]",payload)
            if gs and float(gs.group(2))>0:
                flags.add("observed_unknown")
                unknown.append(channel)
                continue
        if op=="?":
            flags.add("expected_unobserved")
            continue
        if op=="=?":
            flags.add("observed_unknown")
            unknown.append(channel)
            continue
        if op=="UNPARSED":
            unparsed.append(channel)
            continue
        val=parse_payload(op,payload)
        if val is None:
            unparsed.append(channel)
            continue
        if val["v"]==0 and val["hi"]==0:
            flags.add("zero_branch")
        if not val["unc"] and op=="=":
            flags.add("missing_uncertainty")
        if val["bound"]: flags.add("bound")
        if val["approx"]: flags.add("approximate")
        out=outcome(channel,rec["A"],rec["Z"])
        if out is None:
            unparsed.append(channel)
            continue
        parsed.append({"channel":channel,"outcome":out,**val})

    # Treat EC/e+ as a decomposition of a stated B+ total only when their
    # central values sum to that total within rounding tolerance.
    bplus=next((x for x in parsed if x["channel"]=="B+"),None)
    comps=[x for x in parsed if x["channel"] in ("EC","e+")]
    breakdown=False
    if bplus and comps and abs(bplus["v"]-100.0)<=0.15:
        parsed=[x for x in parsed if x["channel"] not in ("EC","e+")]
        breakdown=True
        flags.add("Bplus_components_are_breakdown")
    elif any(x["channel"]=="EC" for x in parsed) and bplus:
        breakdown=True
        flags.add("Bplus_components_added")

    # Delayed beta channels are residual daughters, not additional full decays.
    adjusted=[]
    has_bminus=any(x["channel"]=="B-" for x in parsed)
    has_bplus=any(x["channel"]=="B+" for x in parsed)
    has_ec=any(x["channel"]=="EC" for x in parsed)
    delayed_bminus=[x for x in parsed if x["channel"].startswith("B-") and x["channel"]!="B-"]
    delayed_bplus=[x for x in parsed if x["channel"].startswith("B+") and x["channel"]!="B+"]

    for base in parsed:
        prefix=None
        if base["channel"] in ("B-","B+"):
            prefix=base["channel"]
        elif base["channel"]=="EC" and not has_bplus and delayed_bplus:
            prefix="B+"
        if prefix is None:
            adjusted.append(base)
            continue
        delayed=delayed_bminus if prefix=="B-" else delayed_bplus
        if delayed:
            sum_v=sum(x["v"] if (not x["bound"] or x["op"]==">") else 0.0 for x in delayed)
            sum_lo=sum(x["lo"] for x in delayed)
            sum_hi=sum(x["hi"] for x in delayed)
            b=dict(base)
            b["v"]=base["v"]-sum_v
            b["lo"]=base["lo"]-sum_hi
            b["hi"]=base["hi"]-sum_lo
            b["v"]=min(100.0,max(0.0,b["v"]))
            b["lo"]=max(0.0,b["lo"]); b["hi"]=max(0.0,b["hi"])
            b["unc"]=base["unc"] or any(x["unc"] for x in delayed)
            if b["v"]>TOL:
                adjusted.append(b)
        else:
            adjusted.append(base)

    # Without a measured primary beta branch, delayed products cannot be
    # assigned an independent parent-decay intensity in this ground-state path.
    if not has_bminus:
        adjusted=[x for x in adjusted if not (x["channel"].startswith("B-") and x["channel"]!="B-")]
    if not has_bplus and not has_ec:
        adjusted=[x for x in adjusted if not (x["channel"].startswith("B+") and x["channel"]!="B+")]
    if "B-" in unknown:
        adjusted=[x for x in adjusted if not (x["channel"].startswith("B-") and x["channel"]!="B-")]
    if "B+" in unknown:
        adjusted=[x for x in adjusted if not (x["channel"].startswith("B+") and x["channel"]!="B+")]

    # A >0 lower-bound channel is a real interval even when its lower
    # representative is zero.
    positive=[x for x in adjusted if (x["v"]>0 or (x["bound"] and x["hi"]>0)) and x["outcome"] is not None]
    grouped=combine(positive)
    for g in grouped:
        g["v"]=max(0.0,g["v"])
        g["lo"]=max(0.0,g["lo"])
        g["hi"]=max(0.0,g["hi"])
    grouped.sort(key=lambda x:(-x["v"],str(x["outcome"])))
    blockers=[]
    for channel in unknown:
        if channel in ("B-","B+"):
            blockers.append("unknown_primary:"+channel)
        elif channel in ("EC","e+","EC+B+"):
            blockers.append("unknown_EC_or_eplus")
        elif channel.startswith(("B-","B+")):
            blockers.append("unknown_delayed:"+channel)
        elif outcome(channel,rec["A"],rec["Z"]) is not None:
            blockers.append("unknown_intensity:"+channel)
    if delayed_bminus and not has_bminus:
        blockers.append("delayed_without_measured_primary:B-")
    if delayed_bplus and not has_bplus and not has_ec and "B+" not in unknown:
        blockers.append("delayed_without_measured_primary:B+")
    if "B+" in unknown and delayed_bplus and not has_bplus:
        blockers.append("unknown_intensity:B+")
    if unparsed:
        blockers.extend("unparsed_mode:"+channel for channel in unparsed)
    unknown_count=0
    if grouped:
        known_outcomes={str(x["outcome"]) for x in grouped}
        unknown_count=sum(1 for channel in set(unknown)
                          if outcome(channel,rec["A"],rec["Z"]) is not None
                          and str(outcome(channel,rec["A"],rec["Z"])) not in known_outcomes)
    result={
        "Nuclide":rec["name"],"A":rec["A"],"Z":rec["Z"],
        "Source_Line":rec["line"],"Half_Life":rec["half_life"],
        "Raw_Decay_Modes":rec["raw"],"Selection_Status":"",
        "Selected_Outcome":"","Selected_Percent":"","Selected_Lower_1sigma":"",
        "Selected_Upper_1sigma":"","Outcome_Count":len(grouped)+unknown_count,
        "Blockers":"|".join(sorted(set(blockers))),
        "Flags":"|".join(x for x in ["IS","missing_uncertainty","bound","observed_unknown","expected_unobserved","approximate","Bplus_components_are_breakdown","Bplus_components_added","zero_branch"] if x in flags),
    }
    if not grouped:
        result["Selection_Status"]="No_Quantified_Outcome"
        return result, grouped
    winner=grouped[0]
    # A numerical tie is not broken by textual order.
    if len(grouped)>1 and abs(winner["v"]-grouped[1]["v"])<TOL:
        result["Selection_Status"]="Unresolved_Tie"
        return result, grouped
    if blockers:
        result["Selection_Status"]="Unresolved_Blocking_Channel"
        return result, grouped
    for other in grouped[1:]:
        if winner["lo"] <= other["hi"]+TOL:
            result["Selection_Status"]="Unresolved_Overlapping_Intervals"
            return result, grouped
    if winner["approx"]:
        status="Dominant_Approximate"
    elif winner["bound"] or any(x["bound"] for x in grouped):
        status="Dominant_Bound_Resolved"
    elif winner["unc"]:
        status="Dominant_Resolved_1sigma"
    else:
        status="Dominant_PointEstimate_No_Uncertainty"
    result["Selection_Status"]=status
    result["Selected_Outcome"]=("TERM:SF" if winner["outcome"]=="TERM:SF"
                                else f"{winner['outcome'][0]},{winner['outcome'][1]}")
    result["Selected_Percent"]=winner["v"]
    result["Selected_Lower_1sigma"]=winner["lo"]
    result["Selected_Upper_1sigma"]=winner["hi"]
    return result,grouped

def close(a,b):
    try: return abs(float(a)-float(b))<=1e-8
    except (TypeError,ValueError): return str(a)==str(b)

def main():
    root=Path(__file__).resolve().parents[1]
    source=root/"data/raw/nubase_4.mas20.txt"
    old=root/"outputs/branch_selection_audit_v2.csv"
    if not source.exists() or not old.exists():
        print("Missing NUBASE source or v2 comparison CSV",file=sys.stderr); return 2
    records=[]
    source_count=0
    for no,line in enumerate(source.read_text(encoding="utf-8").splitlines(),1):
        if re.match(r"^\d{3}\s+\d{4}\s+\S+",line): source_count+=1
        rec=parse_fixed(line,no)
        if rec and not rec["stable"]: records.append(rec)
    with old.open(encoding="utf-8-sig",newline="") as f:
        old_rows=list(csv.DictReader(f))
    old_by={r["Nuclide"]:r for r in old_rows}
    new_rows=[]; outcome_counts=Counter(); status_counts=Counter()
    unknown_channels=Counter(); unparsed_channels=Counter()
    for rec in records:
        row,outs=parse_record(rec); new_rows.append(row)
        status_counts[row["Selection_Status"]]+=1
        outcome_counts[len(outs)]+=1
        for x in split_tokens(rec["raw"]):
            if x[1]=="=?": unknown_channels[x[0]]+=1
            if x[1]=="UNPARSED": unparsed_channels[x[0]]+=1
    columns=["Selection_Status","Selected_Outcome","Selected_Percent",
             "Selected_Lower_1sigma","Selected_Upper_1sigma","Outcome_Count","Blockers","Flags"]
    mismatches=[]
    missing=sorted(set(old_by)-{r["Nuclide"] for r in new_rows})
    extra=sorted({r["Nuclide"] for r in new_rows}-set(old_by))
    for row in new_rows:
        oldrow=old_by.get(row["Nuclide"])
        if not oldrow: continue
        diffs=[]
        for col in columns:
            if col=="Outcome_Count":
                same=str(oldrow[col])==str(row[col])
            elif col in ("Selected_Percent","Selected_Lower_1sigma","Selected_Upper_1sigma"):
                same=close(oldrow[col],row[col])
            else:
                same=str(oldrow[col])==str(row[col])
            if not same: diffs.append(col)
        if diffs:
            mismatches.append({"Nuclide":row["Nuclide"],"columns":diffs,
                "old":{c:oldrow[c] for c in diffs},"new":{c:row[c] for c in diffs}})
    new_by_name={r["Nuclide"]:r for r in new_rows}
    anchors={
        "8Li":("4,2",100.0,None),
        "8B":("4,2",100.0,None),
        "9C":("9,5",54.1,None),
        "11Li":("10,4",86.3,None),
        "256Fm":("TERM:SF",91.9,"Dominant_Resolved_1sigma"),
        "261Rf":("TERM:SF",82.0,"Dominant_Resolved_1sigma"),
        "262Db":("",None,"Unresolved_Overlapping_Intervals"),
        "263Db":("",None,"Unresolved_Overlapping_Intervals"),
        "41Si":("40,15",55.0,"Dominant_Bound_Resolved"),
        "68Fe":("",None,"Unresolved_Overlapping_Intervals"),
        "24Ne":("",None,"No_Quantified_Outcome"),
        "77Ga":("",None,"No_Quantified_Outcome"),
        "140Tb":("140,64",99.74,None),
        "228Np":("228,92",58.988,None),
        "188Bi":("",None,"Unresolved_Blocking_Channel"),
        "192At":("",None,"Unresolved_Blocking_Channel"),
        "196At":("",None,"Unresolved_Blocking_Channel"),
        "232Pu":("",None,"Unresolved_Blocking_Channel"),
    }
    anchor_errors=[]
    for name,(expected_outcome,expected_percent,expected_status) in anchors.items():
        row=new_by_name.get(name)
        if row is None:
            anchor_errors.append(f"{name}: missing from reparse")
            continue
        if row["Selected_Outcome"]!=expected_outcome:
            anchor_errors.append(f"{name}: outcome {row['Selected_Outcome']} != {expected_outcome}")
        if expected_percent is not None and not close(row["Selected_Percent"],expected_percent):
            anchor_errors.append(f"{name}: percent {row['Selected_Percent']} != {expected_percent}")
        if expected_status and row["Selection_Status"]!=expected_status:
            anchor_errors.append(f"{name}: status {row['Selection_Status']} != {expected_status}")
    mismatch_cols=Counter(col for m in mismatches for col in m["columns"])
    selected_outcome_mismatch_rows=sum(1 for m in mismatches if "Selected_Outcome" in m["columns"])
    selected_percent_mismatch_rows=sum(1 for m in mismatches if "Selected_Percent" in m["columns"])
    report={
        "source_records":source_count,"unstable_ground_state_records":len(records),
        "old_branch_rows":len(old_rows),"newly_parsed_rows":len(new_rows),
        "status_counts":dict(sorted(status_counts.items())),
        "mismatch_rows":len(mismatches),"missing_old_keys":missing,
        "extra_new_keys":extra,"mismatch_column_counts":dict(mismatch_cols),
        "selected_outcome_mismatch_rows":selected_outcome_mismatch_rows,
        "selected_outcome_match_rows":len(new_rows)-selected_outcome_mismatch_rows,
        "selected_percent_mismatch_rows":selected_percent_mismatch_rows,
        "selected_percent_match_rows":len(new_rows)-selected_percent_mismatch_rows,
        "anchor_case_count":len(anchors),
        "anchor_case_errors":anchor_errors,
        "unparsed_channel_names":dict(sorted(unparsed_channels.items())),
        "observed_unknown_channel_names":dict(sorted(unknown_channels.items())),
        "mismatch_examples":mismatches[:150],
        "selection_differences":[m for m in mismatches if any(
            col in m["columns"] for col in
            ["Selected_Outcome","Selected_Percent","Selected_Lower_1sigma","Selected_Upper_1sigma","Outcome_Count"])],
        "all_rows_match":not mismatches and not missing and not extra,
        "all_anchor_cases_passed":not anchor_errors
    }
    out=root/"outputs/branch_selection_reproduction_v3.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print("REPORT_JSON="+str(out))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
