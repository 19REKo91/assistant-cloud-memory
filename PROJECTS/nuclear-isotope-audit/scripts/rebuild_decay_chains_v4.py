#!/usr/bin/env python3
"""Rebuild v4 dominant-path decay chains with explicit daughter-state support."""
from __future__ import annotations
import csv, json, re
from collections import defaultdict
from pathlib import Path
import reproduce_branch_selection_v4 as v4

def fixed_record_all(line, line_no):
    if not re.match(r"^\d{3}\s+\d{4}\s+\S+",line):
        return None
    a=int(line[0:3]); zzi=line[4:8]
    z,isomer=int(zzi[:3]),int(zzi[3])
    name=line[11:16].strip()
    hl=line[69:78].strip() if len(line)>=78 else ""
    raw=line[119:209].strip() if len(line)>119 else ""
    return {"A":a,"Z":z,"Isomer_Index":isomer,"Nuclide":name,
            "Node":f"{name}#i{isomer}" if isomer else name,
            "Source_Line":line_no,"Half_Life":hl,"Raw_Decay_Modes":raw,
            "Stable":isomer==0 and hl=="stbl"}

def group_candidates(candidates):
    groups=defaultdict(list)
    for x in candidates:
        groups[str(x["outcome"])].append(x)
    grouped=[]
    for key,items in groups.items():
        grouped.append({"outcome":key,"channels":[x["channel"] for x in items],
            "value":sum(x["reported_value"] for x in items) if all(x["reported_value"] is not None for x in items) else None,
            "lower":sum(x["lower"] for x in items),"upper":min(100.0,sum(x["upper"] for x in items)),
            "qualifiers":[x["qualifier"] for x in items],
            "all_have_reported_uncertainty":all(x["has_reported_uncertainty"] for x in items),
            "channel_count":len(items),"classes":[x["class"] for x in items]})
    return sorted(grouped,key=lambda x:x["outcome"])

def state_outcome_to_node(outcome, a, z, iso_records, current_iso=None):
    if outcome=="TERMINAL:SYMMETRIC_ALPHA_SPLIT":
        return None,"TERMINAL_SYMMETRIC_ALPHA_SPLIT"
    if outcome.startswith("TERMINAL:SF"):
        return None,"TERMINAL_SF"
    if outcome.startswith("TERMINAL:CLUSTER"):
        return None,"TERMINAL_CLUSTER"
    m=re.fullmatch(r"STATE:GS:\((\d+), (\d+)\)",outcome)
    if m:
        da,dz=int(m.group(1)),int(m.group(2))
        return (da,dz,0),None
    m=re.fullmatch(r"STATE:M(\d*):\((\d+), (\d+)\)",outcome)
    if m:
        explicit=int(m.group(1)) if m.group(1) else None
        da,dz=int(m.group(2)),int(m.group(3))
        candidates=iso_records.get((da,dz),[])
        if explicit is not None:
            matches=[x for x in candidates if x["Isomer_Index"]==explicit]
        else:
            matches=[x for x in candidates if current_iso is None or x["Isomer_Index"]!=current_iso]
        if len(matches)==1:
            return (da,dz,matches[0]["Isomer_Index"]),None
        return None,"ISOMER_MAPPING_AMBIGUOUS" if matches else "ISOMER_RECORD_MISSING"
    m=re.fullmatch(r"\((\d+), (\d+)\)",outcome)
    if m:
        return (int(m.group(1)),int(m.group(2)),0),None
    return None,"UNRECOGNIZED_DAUGHTER_OUTCOME"

def build_isomer_selection(record, iso_records):
    a,z,idx=record["A"],record["Z"],record["Isomer_Index"]
    parsed=[]; unknown=[]; unparsed=[]; unobserved=[]; blockers=[]
    active=iso_records.get((a,z),[])
    for ch,op,payload,rawtok in v4.tokenize(record["Raw_Decay_Modes"]):
        if op=="?":
            unobserved.append(ch); continue
        if op=="=?":
            unknown.append(ch); continue
        val=v4.parse_value(op,payload)
        if val is None:
            unparsed.append(ch); continue
        feeding=v4.parse_state_feeding(payload)
        if ch=="IT":
            if feeding:
                for state,pct in (("gs",feeding["gs"]),("m",feeding["m"])):
                    if pct<=0: continue
                    if state=="gs":
                        outcome=f"STATE:GS:({a}, {z})"
                    else:
                        targets=[x for x in active if x["Isomer_Index"]!=idx]
                        if len(targets)!=1:
                            blockers.append("IT_isomer_target_ambiguous")
                            continue
                        outcome=f"STATE:M{targets[0]['Isomer_Index']}:({a}, {z})"
                    share=pct/val["reported_value"] if val["reported_value"] else 0
                    parsed.append({**val,"channel":f"IT [{state}]","outcome":outcome,
                        "reported_value":pct,"lower":val["lower"]*share,
                        "upper":val["upper"]*share,"class":"internal_transition",
                        "state_feeding":None})
            else:
                if len(active)==1 and active[0]["Isomer_Index"]==idx:
                    outcome=f"STATE:GS:({a}, {z})"
                else:
                    blockers.append("IT_target_not_uniquely_identified")
                    continue
                parsed.append({**val,"channel":ch,"outcome":outcome,
                               "class":"internal_transition","state_feeding":None})
            continue
        out=v4.daughter(ch,a,z)
        if out is None or v4.classify_channel(ch)=="unclassified":
            unparsed.append(ch); continue
        item={**val,"channel":ch,"outcome":out,"class":v4.classify_channel(ch),
              "state_feeding":feeding}
        if item["class"].startswith("delayed_"):
            blockers.append("isomer_delayed_beta_requires_separate_accounting")
        parsed.extend(v4.split_state_feeding(item))
    if unknown: blockers.append("observed_unknown:"+",".join(sorted(set(unknown))))
    if unparsed: blockers.append("unparsed:"+",".join(sorted(set(unparsed))))
    groups=group_candidates(parsed)
    status,selected=v4.select_outcome(groups,blockers)
    return {"Nuclide":record["Nuclide"],"A":a,"Z":z,"Isomer_Index":idx,
            "Node":record["Node"],"Source_Line":record["Source_Line"],
            "Half_Life":record["Half_Life"],"Raw_Decay_Modes":record["Raw_Decay_Modes"],
            "Selection_Status":status,"Selected_Outcome":selected,
            "Blockers":"|".join(blockers),"Candidate_Outcomes_JSON":json.dumps(groups,ensure_ascii=False)}

def load_csv(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def main():
    root=Path(__file__).resolve().parents[1]
    raw_path=root/"data/raw/nubase_4.mas20.txt"
    outdir=root/"outputs"
    selection_path=outdir/"branch_selection_v4.csv"
    if not raw_path.exists() or not selection_path.exists():
        raise SystemExit("Missing v4 parser output or raw NUBASE2020 source")
    records=[]
    for line_no,line in enumerate(raw_path.read_text(encoding="utf-8").splitlines(),1):
        r=fixed_record_all(line,line_no)
        if r: records.append(r)
    ground={ (r["A"],r["Z"]):r for r in records if r["Isomer_Index"]==0 }
    stable={(r["A"],r["Z"]) for r in records if r["Isomer_Index"]==0 and r["Stable"]}
    isomers=defaultdict(list)
    for r in records:
        if r["Isomer_Index"]>0 and (r["Half_Life"] or r["Raw_Decay_Modes"]):
            isomers[(r["A"],r["Z"])].append(r)
    isomer_selection={}
    isomer_rows=[]
    selection_rows=load_csv(selection_path)
    ground_selection={(int(r["A"]),int(r["Z"])):r for r in selection_rows}
    starts=sorted(selection_rows,key=lambda r:(int(r["Z"]),int(r["A"])))
    summary=[]; steps=[]
    for start in starts:
        start_a,start_z=int(start["A"]),int(start["Z"])
        chain_id=f"{start['Nuclide']}_Z{start_z}_A{start_a}"
        current=(start_a,start_z,0)
        seen=set()
        path_probability=100.0
        probability_known=True
        terminal_status=""
        stop_selection_status=""
        stop_reason=""
        end_node=ground.get((start_a,start_z),{}).get("Nuclide",start["Nuclide"])
        end_state="ground_state"
        step_no=0
        for _ in range(200):
            if current in seen:
                terminal_status="CYCLE_DETECTED"; stop_reason="node_revisited"; break
            seen.add(current)
            a,z,iso=current
            if iso==0:
                if (a,z) in stable:
                    terminal_status="STABLE"; end_node=ground[(a,z)]["Nuclide"]; end_state="ground_state"; break
                row=ground_selection.get((a,z))
                if row is None:
                    terminal_status="DAUGHTER_MISSING"; stop_reason="no_ground_state_selection_record"; break
                status=row["Selection_Status"]
                selected=row["Selected_Outcome"]
                node_name=ground.get((a,z),{}).get("Nuclide",f"A{a}Z{z}")
                groups=json.loads(row["Candidate_Outcomes_JSON"])
                record_line=int(row["Source_Line"])
            else:
                recs=[x for x in isomers.get((a,z),[]) if x["Isomer_Index"]==iso]
                if len(recs)!=1:
                    terminal_status="ISOMER_RECORD_MISSING"; stop_reason="isomer_index_not_unique"; break
                rec=recs[0]; node_name=rec["Node"]; record_line=rec["Source_Line"]
                if current not in isomer_selection:
                    isomer_selection[current]=build_isomer_selection(rec,isomers)
                    isomer_rows.append(isomer_selection[current])
                row=isomer_selection[current]
                status=row["Selection_Status"]; selected=row["Selected_Outcome"]
                groups=json.loads(row["Candidate_Outcomes_JSON"])
            end_node=node_name
            end_state="ground_state" if iso==0 else f"isomer_{iso}"
            if not selected:
                terminal_status=("NO_QUANTIFIED_OUTCOME" if status=="No_Quantified_Outcome"
                                 else "REVIEW_REQUIRED" if status=="Review_Required"
                                 else "UNRESOLVED_SELECTION")
                stop_selection_status=status
                stop_reason=row.get("Blockers","") or status
                break
            group=next((x for x in groups if x["outcome"]==selected),None)
            if group is None:
                terminal_status="SELECTED_GROUP_MISSING"; stop_reason="selection_not_in_candidate_groups"; break
            step_no+=1
            qualifiers=group["qualifiers"]
            if group["value"] is None or any(q in ("approximate","upper_limit","lower_limit") for q in qualifiers):
                probability_known=False
            elif probability_known:
                path_probability*=float(group["value"])/100.0
            node,next_error=state_outcome_to_node(selected,a,z,isomers,current_iso=iso if iso else None)
            daughter_name=""
            daughter_state=""
            daughter_a=daughter_z=""
            event_type="transition"
            if next_error:
                event_type=next_error
                terminal_status=next_error
                stop_reason=selected
                if next_error=="TERMINAL_SYMMETRIC_ALPHA_SPLIT":
                    daughter_name="4He+4He"
                    daughter_state="stable_fragments"
                    daughter_a,daughter_z=4,2
                    end_node=daughter_name
                    end_state=daughter_state
            elif node is None:
                event_type=terminal_status
                stop_reason=selected
            else:
                daughter_a,daughter_z,daughter_iso=node
                daughter_state="ground_state" if daughter_iso==0 else f"isomer_{daughter_iso}"
                if daughter_iso==0:
                    daughter_name=ground.get((daughter_a,daughter_z),{}).get("Nuclide","")
                else:
                    matches=[x for x in isomers.get((daughter_a,daughter_z),[]) if x["Isomer_Index"]==daughter_iso]
                    daughter_name=matches[0]["Node"] if len(matches)==1 else ""
            steps.append({"Chain_ID":chain_id,"Step":step_no,"Parent_Nuclide":node_name,
                "Parent_A":a,"Parent_Z":z,"Parent_Isomer_Index":iso,
                "Branch_Channels":";".join(group["channels"]),"Branch_Value":group["value"] if group["value"] is not None else "",
                "Branch_Lower":group["lower"],"Branch_Upper":group["upper"],
                "Branch_Qualifiers":json.dumps(qualifiers),"Selection_Status":status,
                "Daughter_Outcome":selected,"Daughter_Nuclide":daughter_name,
                "Daughter_State":daughter_state,"Daughter_A":daughter_a,"Daughter_Z":daughter_z,
                "Daughter_Multiplicity":2 if event_type=="TERMINAL_SYMMETRIC_ALPHA_SPLIT" else (1 if daughter_name else ""),
                "Cumulative_Path_Intensity_Percent":path_probability if probability_known else "",
                "Event_Type":event_type})
            if next_error or node is None:
                break
            current=node
            if daughter_iso==0 and (daughter_a,daughter_z) in stable:
                terminal_status="STABLE"; end_node=daughter_name; end_state="ground_state"; break
            if daughter_iso>0 and not daughter_name:
                terminal_status="ISOMER_RECORD_MISSING"; stop_reason="daughter_isomer_not_unique"; break
            end_node=daughter_name
            end_state=daughter_state
        else:
            terminal_status="MAX_STEPS_REACHED"; stop_reason="step_limit_200"
        if not terminal_status:
            terminal_status="MAX_STEPS_REACHED"; stop_reason="step_limit_200"
        summary.append({"Chain_ID":chain_id,"Start_Nuclide":start["Nuclide"],
            "Start_A":start_a,"Start_Z":start_z,"Steps":step_no,
            "End_Nuclide":end_node,"End_State":end_state,
            "Terminal_Status":terminal_status,"Stop_Selection_Status":stop_selection_status,
            "Stop_Reason":stop_reason,
            "Cumulative_Path_Intensity_Percent":path_probability if probability_known else ""})
    outdir.mkdir(exist_ok=True)
    def write_csv(path,rows):
        if not rows:return
        with path.open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    write_csv(outdir/"decay_chains_v4_summary.csv",summary)
    write_csv(outdir/"decay_chains_v4_steps.csv",steps)
    write_csv(outdir/"isomer_branch_selection_v4.csv",isomer_rows)
    counts={}
    for row in summary: counts[row["Terminal_Status"]]=counts.get(row["Terminal_Status"],0)+1
    if len(summary)!=3305: raise SystemExit(f"Expected 3305 chains, got {len(summary)}")
    if len({x["Chain_ID"] for x in summary})!=len(summary): raise SystemExit("Duplicate chain IDs")
    report={"starting_ground_state_chains":len(summary),"step_rows":len(steps),
            "isomer_records_followed":len(isomer_rows),"terminal_status_counts":dict(sorted(counts.items())),
            "isomer_nodes_reached":sum(1 for x in steps if x["Parent_Isomer_Index"]>0),
            "outputs":["decay_chains_v4_summary.csv","decay_chains_v4_steps.csv","isomer_branch_selection_v4.csv"]}
    (outdir/"decay_chains_v4_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
