#!/usr/bin/env python3
"""Conservative NUBASE2020 channel-ledger and branch-selection audit v4.

This is a new, non-destructive parser. It does not overwrite v2/v3 products.
It emits a raw-channel ledger and per-nuclide selection summary. Chain
reconstruction is intentionally a separate stage and is not performed here.
"""
from __future__ import annotations
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ELEMENTS = ["","H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al","Si","P","S","Cl","Ar","K","Ca","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","I","Xe","Cs","Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa","U","Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db","Sg","Bh","Hs","Mt","Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"]
Z_BY_SYMBOL={s:z for z,s in enumerate(ELEMENTS) if s}
NUM=r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
TOL=1e-9

def fixed_record(line, line_no):
    if not re.match(r"^\d{3}\s+\d{4}\s+\S+",line): return None
    a=int(line[0:3]); zzi=line[4:8]; z,isomer=int(zzi[:3]),int(zzi[3])
    if isomer != 0: return None
    name=line[11:16].strip()
    hl=line[69:78].strip() if len(line)>=78 else ""
    raw=line[119:209].strip() if len(line)>119 else ""
    return {"A":a,"Z":z,"Nuclide":name,"Source_Line":line_no,"Half_Life":hl,"Raw_Decay_Modes":raw,"Stable":hl=="stbl"}

def tokenize(raw):
    tokens=[]
    for raw_token in raw.split(";"):
        t=raw_token.strip()
        if not t or t.startswith("IS="): continue
        compound=re.fullmatch(r"([A-Za-z0-9+-]+)\s+\?\s+([A-Za-z0-9+-]+)\s+\?",t)
        if compound:
            tokens.extend([(compound.group(1),"?","",t),
                           (compound.group(2),"?","",t)])
            continue
        m=re.match(r"^(.*?)([=<>~])\s*(.*)$",t)
        if m:
            ch,op,payload=m.group(1).strip(),m.group(2),m.group(3).strip()
            if payload=="?": op="=?"
            tokens.append((ch,op,payload,t)); continue
        m=re.match(r"^(.*?)\s+\?$",t)
        if m: tokens.append((m.group(1).strip(),"?","",t))
        else: tokens.append((t,"UNPARSED","",t))
    return tokens

def parse_state_feeding(payload):
    """Parse absolute gs/m feeding intensities and verify their sum matches the channel."""
    m=re.search(r"\[gs\s*=\s*("+NUM+r")\s*,\s*m\s*=\s*("+NUM+r")\s*\]",payload)
    if not m:
        return None
    base=re.match(rf"^({NUM})",payload)
    if not base:
        raise ValueError(f"Missing channel intensity for state-feeding split: {payload}")
    total=float(base.group(1))
    gs=float(m.group(1)); isomer=float(m.group(2))
    if gs<0 or isomer<0 or gs>100 or isomer>100 or abs(gs+isomer-total)>0.1:
        raise ValueError(f"Invalid daughter-state feeding split: {payload}")
    return {"gs":gs,"m":isomer,"channel_total":total}

def split_state_feeding(item):
    """Expand a branch into absolute ground/isomer daughter intensities."""
    feeding=item.get("state_feeding")
    if not feeding:
        return [item]
    base=item.get("reported_value")
    if item.get("operator")!="=" or base is None or base<=0:
        raise ValueError(f"Cannot split non-numeric state-feeding branch: {item['channel']}")
    result=[]
    for state,pct in (("gs",feeding["gs"]),("m",feeding["m"])):
        if pct<=0:
            continue
        share=pct/base
        x=dict(item)
        x["channel"]=item["channel"]+f" [{state}]"
        x["outcome"]=f"STATE:{state.upper()}:{item['outcome']}"
        x["reported_value"]=pct
        x["lower"]=item["lower"]*share
        x["upper"]=item["upper"]*share
        x["state_feeding"]=None
        result.append(x)
    return result

def parse_value(op,payload):
    if op in ("?","=?","UNPARSED"): return None
    clean=payload.split("[",1)[0].replace("#","").strip()
    m=re.match(rf"^({NUM})(.*)$",clean)
    if not m: return None
    v=float(m.group(1)); rest=m.group(2).strip()
    unc=None
    if rest:
        asym=re.match(rf"^\+({NUM})-({NUM})$",rest)
        if asym:
            unc=(float(asym.group(2)),float(asym.group(1)))
        else:
            um=re.fullmatch(NUM,rest)
            if um:
                errtxt=um.group(0); err=abs(float(errtxt))
                if re.fullmatch(r"\d+",errtxt):
                    vm=re.match(r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:[eE]([+-]?\d+))?$",m.group(1))
                    mant=vm.group(1) if vm else m.group(1)
                    exp=int(vm.group(2) or 0) if vm else 0
                    decimals=len(mant.split(".",1)[1]) if "." in mant else 0
                    err*=10.0**(exp-decimals)
                unc=(err,err)
    lo=v-(unc[0] if unc else 0.0); hi=v+(unc[1] if unc else 0.0)
    if op=="<": lo,hi=0.0,v
    elif op==">": lo,hi=v,100.0
    elif op=="~": lo,hi=0.0,100.0
    lo=max(0.0,lo); hi=min(100.0,hi)
    return {"reported_value":v,"uncertainty_minus":unc[0] if unc else None,
            "uncertainty_plus":unc[1] if unc else None,"lower":lo,"upper":hi,
            "operator":op,"qualifier":"approximate" if op=="~" else ("upper_limit" if op=="<" else ("lower_limit" if op==">" else "point")),
            "has_reported_uncertainty":unc is not None}

def particle_delta(p):
    fixed={"A":(4,2),"n":(1,0),"p":(1,1),"d":(2,1),"t":(3,1),"3He":(3,2),"3H":(3,1)}
    if p in fixed:return fixed[p]
    m=re.fullmatch(r"(\d+)(n|p)",p)
    if m:
        k=int(m.group(1));return (k,0 if m.group(2)=="n" else k)
    m=re.fullmatch(r"(\d+)([A-Z][a-z]?)",p)
    if m and m.group(2) in Z_BY_SYMBOL:return int(m.group(1)),Z_BY_SYMBOL[m.group(2)]
    return None

def daughter(channel,a,z):
    if channel=="A" and a==8 and z==4:
        return "TERMINAL:SYMMETRIC_ALPHA_SPLIT"
    if channel=="SF" or channel in ("B-SF","B+SF"): return "TERMINAL:SF"
    if channel=="B-": return (a,z+1)
    if channel in ("B+","EC","e+","EC+B+"): return (a,z-1)
    if channel=="2B-": return (a,z+2)
    if channel=="2B+": return (a,z-2)
    if channel.startswith("B-") and channel!="B-SF":
        p=channel[2:]; d=particle_delta(p)
        if d:return (a-d[0],z+1-d[1])
    if channel.startswith("B+") and channel!="B+SF":
        p=channel[2:]; d=particle_delta(p)
        if p=="pA":return (a-5,z-4)
        if d:return (a-d[0],z-1-d[1])
    d=particle_delta(channel)
    if d:return (a-d[0],z-d[1])
    if "+" in channel:
        return "TERMINAL:CLUSTER:"+channel
    return None

def classify_channel(ch):
    # Beta-delayed fission is a delayed branch of beta decay, not an
    # independent spontaneous-fission mode. Keep it in the beta accounting.
    if ch.startswith("B-") and ch!="B-": return "delayed_beta_minus"
    if ch.startswith("B+") and ch!="B+": return "delayed_beta_plus"
    if ch=="SF": return "terminal_fission"
    if ch in ("B-","B+","EC","e+","EC+B+","2B-","2B+"): return "primary_beta_or_capture"
    if ch=="A": return "alpha"
    if particle_delta(ch): return "particle_emission"
    if "+" in ch:return "terminal_or_cluster"
    return "unclassified"

def interval_compare(winner, other):
    # A strict interval separation is needed for a resolved ranking.
    return winner["lower"] > other["upper"] + TOL

def resolve_bplus_components(parsed, rounding_tolerance=0.1):
    """Resolve B+ aggregate vs measured EC/e+ components conservatively.

    NUBASE uses B+ for EC+e+ in aggregate form, but some records list
    EC and positron emission separately as EC and B+ when the values form
    the observed primary total. Ambiguous combinations are review blockers.
    Returns (channels_to_exclude, error, interpretation).
    """
    total=[x for x in parsed if x["channel"]=="B+"]
    ec=[x for x in parsed if x["channel"]=="EC"]
    positron=[x for x in parsed if x["channel"]=="e+"]
    if not total or not (ec or positron):
        return set(), None, "no_aggregate_component_overlap"
    if len(total)!=1 or len(ec)>1 or len(positron)>1:
        return set(), "missing_or_duplicate_component", "review"
    # When aggregate B+ is explicitly 100% of parent decays, a single
    # accompanying EC/e+ field is necessarily a component. If both are
    # reported, still require their combined intervals to be compatible
    # with the 100% aggregate.
    if total[0].get("operator")=="=" and total[0].get("reported_value",0)>=99.999:
        if ec and positron:
            component_lower=ec[0]["lower"]+positron[0]["lower"]
            component_upper=min(100.0,ec[0]["upper"]+positron[0]["upper"])
            if component_upper+rounding_tolerance<total[0]["lower"] or total[0]["upper"]+rounding_tolerance<component_lower:
                return set(),"component_sum_inconsistent_with_Bplus","review"
        return {x["channel"] for x in ec+positron}, None, "aggregate_with_measured_components"
    if ec and positron:
        parts=[total[0],ec[0],positron[0]]
        if any(x.get("operator")!="=" for x in parts):
            return set(), "components_not_reported_as_numeric_values", "review"
        component_lower=ec[0]["lower"]+positron[0]["lower"]
        component_upper=ec[0]["upper"]+positron[0]["upper"]
        if component_upper+rounding_tolerance<total[0]["lower"] or total[0]["upper"]+rounding_tolerance<component_lower:
            return set(), "component_sum_inconsistent_with_Bplus", "review"
        return {"EC","e+"}, None, "aggregate_with_measured_components"
    if ec and not positron:
        parts=[total[0],ec[0]]
        if any(x.get("operator")!="=" for x in parts):
            return set(), "incomplete_or_non_numeric_EC_positron_split", "review"
        # If EC alone exceeds the B+ value, B+ cannot be the aggregate
        # containing EC. Accept the separate EC + positron interpretation
        # only when all quantified primary branches normalize to 100%.
        if ec[0]["lower"]<=total[0]["upper"]:
            return set(), "ambiguous_Bplus_and_EC_without_eplus", "review"
        other_primary=[x for x in parsed
                       if not x["class"].startswith("delayed_")
                       and x["channel"] not in ("B+","EC","e+")]
        if any(x.get("operator")!="=" for x in other_primary):
            return set(), "non_numeric_competing_primary_branch", "review"
        lower=total[0]["lower"]+ec[0]["lower"]+sum(x["lower"] for x in other_primary)
        upper=total[0]["upper"]+ec[0]["upper"]+sum(x["upper"] for x in other_primary)
        if lower-rounding_tolerance<=100.0<=upper+rounding_tolerance:
            return set(), None, "separate_EC_and_positron"
        return set(), "EC_plus_Bplus_does_not_normalize_primary_total", "review"
    return set(), "incomplete_or_non_numeric_EC_positron_split", "review"

def combine_primary_channels(channels, combined_name):
    """Combine same-daughter EC/e+ primary components without double counting."""
    if len(channels)==1:
        item=dict(channels[0])
        item["channel"]=combined_name
        item["derived_from"]=[channels[0]["channel"]]
        return item
    has_central=all(x.get("operator")=="=" for x in channels)
    central=sum(x["reported_value"] for x in channels) if has_central else None
    return {
        "reported_value":central,
        "lower":sum(x["lower"] for x in channels),
        "upper":min(100.0,sum(x["upper"] for x in channels)),
        "qualifier":"derived_interval",
        "has_reported_uncertainty":False,
        "operator":"=" if has_central else "derived",
        "channel":combined_name,
        "outcome":channels[0]["outcome"],
        "class":"primary_beta_or_capture",
        "derived_from":[x["channel"] for x in channels],
    }

def resolve_beta_plus_parent(parsed, unobserved, unknown, component_error,
                             component_mode, parent_outcome):
    """Find beta-plus parent intensity from aggregate B+ or measured EC/e+ parts."""
    if "B+" in unobserved or "B+" in unknown:
        return None, set(), "aggregate_Bplus_unknown_or_unobserved"
    if component_error:
        return None, set(), component_error
    bplus=[x for x in parsed if x["channel"]=="B+"]
    ec=[x for x in parsed if x["channel"]=="EC"]
    positron=[x for x in parsed if x["channel"]=="e+"]
    if bplus:
        if component_mode=="aggregate_with_measured_components":
            parent=dict(bplus[0])
            replace={"B+","EC","e+"}
        elif component_mode=="separate_EC_and_positron":
            if len(ec)!=1:
                return None,set(),"missing_EC_component_for_separate_Bplus"
            parent=combine_primary_channels([ec[0],bplus[0]],"B+ [EC+B+]")
            replace={"EC","B+"}
        else:
            parent=dict(bplus[0])
            replace={"B+"}
    else:
        components=ec+positron
        if not components:
            return None,set(),"missing_Bplus_or_EC_eplus_parent"
        if any(name in unobserved or name in unknown for name in ("EC","e+")):
            return None,set(),"EC_eplus_parent_not_fully_quantified"
        parent=combine_primary_channels(components,"B+ ["+"+".join(x["channel"] for x in components)+"]")
        replace={x["channel"] for x in components}
    parent["outcome"]=parent_outcome
    return parent,replace,None

def derive_primary_residual(primary, delayed, parent_channel, parent_outcome, residual_label=None):
    """Subtract quantified beta-delayed branches from the primary beta branch.

    Uses conservative interval subtraction. A derived central value is kept
    only when every input uses the numeric '=' operator; '~', '<', and '>'
    inputs produce bounds only.
    """
    if len(primary)!=1:
        return None, "missing_or_multiple_primary_beta"
    p=primary[0]
    # A reported number attached to ~, <, or > is not a central estimate.
    # In those cases derive only an interval and leave the representative blank.
    has_central=all(x.get("operator")=="=" for x in [p]+delayed)
    central=(p["reported_value"]-sum(x["reported_value"] for x in delayed)) if has_central else None
    lower=max(0.0,p["lower"]-sum(x["upper"] for x in delayed))
    upper=min(100.0,p["upper"]-sum(x["lower"] for x in delayed))
    if (central is not None and central < -TOL) or lower > upper + TOL:
        return None, "delayed_intensities_exceed_primary_beta"
    if central is not None: central=max(0.0,central)
    return {
        "reported_value":central,
        "lower":lower,
        "upper":upper,
        "qualifier":"derived_interval",
        "has_reported_uncertainty":False,
        "operator":"derived",
        "channel":residual_label or parent_channel+" [residual]",
        "outcome":parent_outcome,
        "class":"derived_primary_beta_residual",
        "derived_from":[parent_channel]+[x["channel"] for x in delayed],
        "state_feeding":p.get("state_feeding"),
    }, None

def select_outcome(grouped, blockers):
    """Select only when one outcome dominates all competitors by interval."""
    if blockers:
        if all(str(x).startswith("observed_unknown:") for x in blockers):
            return "Unresolved_Observed_Unknown", ""
        return "Review_Required", ""
    if not grouped:
        return "No_Quantified_Outcome", ""
    approximate_competition=(len(grouped)>1 and any("approximate" in x["qualifiers"] for x in grouped))
    if approximate_competition:
        return "Unresolved_Approximate_Competition", ""
    if len(grouped)==1:
        status="Nominal_Approximate" if "approximate" in grouped[0]["qualifiers"] else "Nominal_PointEstimate"
        return status, grouped[0]["outcome"]
    dominators=[g for g in grouped if all(interval_compare(g, other) for other in grouped if other is not g)]
    if len(dominators)==1:
        winner=dominators[0]
        competitors=[x for x in grouped if x is not winner]
        if any(q in ("upper_limit","lower_limit") for x in [winner]+competitors for q in x["qualifiers"]):
            status="Resolved_By_Bounds"
        elif all(x["all_have_reported_uncertainty"] and x["channel_count"]==1 for x in [winner]+competitors):
            status="Resolved_1sigma"
        elif any("derived_interval" in x["qualifiers"] for x in [winner]+competitors):
            status="Resolved_By_Conservative_Intervals"
        else:
            status="Nominal_PointEstimate"
        return status, winner["outcome"]
    if all(abs(x["lower"]-x["upper"])<=TOL and x["value"] is not None for x in grouped) and len({round(x["value"],12) for x in grouped})==1:
        return "Unresolved_Tie", ""
    return "Unresolved_Overlapping_Intervals", ""

def main():
    root=Path(__file__).resolve().parents[1]
    src=root/"data/raw/nubase_4.mas20.txt"
    outdir=root/"outputs"
    if not src.exists(): raise SystemExit("Missing raw NUBASE2020 source")
    records=[]; source_count=0
    for no,line in enumerate(src.read_text(encoding="utf-8").splitlines(),1):
        if re.match(r"^\d{3}\s+\d{4}\s+\S+",line):source_count+=1
        r=fixed_record(line,no)
        if r and not r["Stable"]:records.append(r)

    channel_rows=[]; summaries=[]; status_counts=Counter(); raw_count=Counter()
    record_keys=[(r["A"],r["Z"],r["Nuclide"]) for r in records]
    source_lines=[r["Source_Line"] for r in records]
    if len(record_keys)!=len(set(record_keys)):
        raise SystemExit("Duplicate ground-state nuclide keys detected")
    if len(source_lines)!=len(set(source_lines)):
        raise SystemExit("Duplicate source-line references detected")
    for r in records:
        parsed=[]; unknown=[]; unobserved=[]; unparsed=[]; flags=[]
        for ch,op,payload,rawtok in tokenize(r["Raw_Decay_Modes"]):
            if op=="?":
                out=daughter(ch,r["A"],r["Z"])
                if out is None or classify_channel(ch)=="unclassified":
                    unparsed.append(ch)
                    selection_use="review_required"
                else:
                    unobserved.append(ch)
                    selection_use="not_quantified"
                channel_rows.append({**{k:r[k] for k in ("Nuclide","A","Z","Source_Line")},"Raw_Channel":ch,"Raw_Token":rawtok,"Channel_Class":classify_channel(ch),"Outcome":str(out),"Operator":"?","Qualifier":"expected_unobserved","Reported_Value":"","Lower_Bound":"","Upper_Bound":"","Selection_Use":selection_use})
                continue
            if op=="=?":
                out=daughter(ch,r["A"],r["Z"])
                if out is None or classify_channel(ch)=="unclassified":
                    unparsed.append(ch)
                unknown.append(ch)
                channel_rows.append({**{k:r[k] for k in ("Nuclide","A","Z","Source_Line")},"Raw_Channel":ch,"Raw_Token":rawtok,"Channel_Class":classify_channel(ch),"Outcome":str(out),"Operator":"=?","Qualifier":"observed_unknown","Reported_Value":"","Lower_Bound":"","Upper_Bound":"","Selection_Use":"blocking_if_daughter_identified"})
                continue
            val=parse_value(op,payload)
            out=daughter(ch,r["A"],r["Z"])
            if op=="UNPARSED" or val is None or out is None:
                unparsed.append(ch)
                channel_rows.append({**{k:r[k] for k in ("Nuclide","A","Z","Source_Line")},"Raw_Channel":ch,"Raw_Token":rawtok,"Channel_Class":classify_channel(ch),"Outcome":str(out),"Operator":op,"Qualifier":"unparsed","Reported_Value":"","Lower_Bound":"","Upper_Bound":"","Selection_Use":"review_required"})
                continue
            state_feeding=parse_state_feeding(payload)
            row={**{k:r[k] for k in ("Nuclide","A","Z","Source_Line")},"Raw_Channel":ch,"Raw_Token":rawtok,"Channel_Class":classify_channel(ch),"Outcome":str(out),"Operator":op,"Qualifier":val["qualifier"],"Reported_Value":val["reported_value"],"Lower_Bound":val["lower"],"Upper_Bound":val["upper"],"GS_Feed_Percent":state_feeding["gs"] if state_feeding else "","Isomer_Feed_Percent":state_feeding["m"] if state_feeding else "","Selection_Use":"candidate"}
            channel_rows.append(row); parsed.append({**val,"channel":ch,"outcome":out,"class":row["Channel_Class"],"state_feeding":state_feeding})
        blockers=[]
        if unknown: blockers.append("observed_unknown:"+",".join(sorted(set(unknown))))
        if unparsed: blockers.append("unparsed:"+",".join(sorted(set(unparsed))))
        delayed=[x for x in parsed if x["class"].startswith("delayed_")]
        bplus_component_channels,bplus_component_error,bplus_component_mode=resolve_bplus_components(parsed)
        if bplus_component_error:
            blockers.append("Bplus_EC_eplus_relationship_review:"+bplus_component_error)
        elif bplus_component_channels:
            for row in channel_rows:
                if row["Source_Line"]==r["Source_Line"] and row["Raw_Channel"] in bplus_component_channels:
                    row["Selection_Use"]="component_of_Bplus"
        elif bplus_component_mode=="separate_EC_and_positron":
            for row in channel_rows:
                if row["Source_Line"]==r["Source_Line"] and row["Raw_Channel"]=="B+":
                    row["Selection_Use"]="separate_positron_branch"
        # Keep non-beta primary channels and delayed-beta branches as
        # independently traceable outcomes. Replace each aggregate B-/B+
        # channel by its residual direct-beta branch when delayed branches
        # are quantified, following the NUBASE2020 section 2.5 relation.
        candidates=[x for x in parsed if x not in delayed and x["channel"] not in ("B-","B+") and x["channel"] not in bplus_component_channels]
        candidates.extend(delayed)
        for beta_channel in ("B-","B+"):
            delayed_for_beta=[x for x in delayed if x["channel"].startswith(beta_channel)]
            primary_for_beta=[x for x in parsed if x["channel"]==beta_channel]
            if delayed_for_beta:
                if beta_channel=="B-":
                    parent,replace_channels,parent_error=(primary_for_beta,{"B-"},None) if len(primary_for_beta)==1 else (None,set(),"missing_or_multiple_primary_beta")
                    parent=[] if parent is None else parent
                else:
                    parent,replace_channels,parent_error=resolve_beta_plus_parent(
                        parsed,unobserved,unknown,bplus_component_error,bplus_component_mode,
                        daughter("B+",r["A"],r["Z"]))
                    parent=[] if parent is None else [parent]
                if parent_error:
                    blockers.append(beta_channel+"_residual:"+parent_error)
                else:
                    candidates=[x for x in candidates if x["channel"] not in replace_channels]
                    for row in channel_rows:
                        if row["Source_Line"]==r["Source_Line"] and row["Raw_Channel"] in replace_channels:
                            row["Selection_Use"]="component_of_beta_residual"
                    residual, residual_error=derive_primary_residual(
                        parent,delayed_for_beta,parent[0]["channel"],
                        daughter(beta_channel,r["A"],r["Z"]),residual_label=beta_channel+" [residual]")
                    if residual_error:
                        blockers.append(beta_channel+"_residual:"+residual_error)
                    else:
                        if (residual["reported_value"] is not None and residual["reported_value"]>0) or residual["upper"]>0:
                            candidates.append(residual)
                        channel_rows.append({**{k:r[k] for k in ("Nuclide","A","Z","Source_Line")},
                            "Raw_Channel":residual["channel"],
                            "Raw_Token":"DERIVED: "+ " - ".join(residual["derived_from"]),
                            "Channel_Class":residual["class"],"Outcome":str(residual["outcome"]),
                            "Operator":"derived","Qualifier":residual["qualifier"],
                            "Reported_Value":residual["reported_value"] if residual["reported_value"] is not None else "",
                            "Lower_Bound":residual["lower"],
                            "Upper_Bound":residual["upper"],
                            "GS_Feed_Percent":residual["state_feeding"]["gs"] if residual.get("state_feeding") else "",
                            "Isomer_Feed_Percent":residual["state_feeding"]["m"] if residual.get("state_feeding") else "",
                            "Selection_Use":"derived_candidate"})
            else:
                candidates.extend(primary_for_beta)
        candidates=[y for x in candidates for y in split_state_feeding(x)]
        candidates=[x for x in candidates if (x["reported_value"] is not None and x["reported_value"]>0) or x["upper"]>0]
        # Group by physical daughter/state while retaining source channels.
        groups=defaultdict(list)
        for x in candidates: groups[str(x["outcome"])].append(x)
        grouped=[]
        for key,items in groups.items():
            grouped.append({"outcome":key,"channels":[x["channel"] for x in items],
                "value":sum(x["reported_value"] for x in items) if all(x["reported_value"] is not None for x in items) else None,
                "lower":sum(x["lower"] for x in items),"upper":min(100.0,sum(x["upper"] for x in items)),
                "qualifiers":[x["qualifier"] for x in items],
                "all_have_reported_uncertainty":all(x["has_reported_uncertainty"] for x in items),
                "channel_count":len(items),
                "classes":[x["class"] for x in items]})
        grouped.sort(key=lambda x:x["outcome"])
        status,selected=select_outcome(grouped,blockers)
        status_counts[status]+=1
        raw_n=sum(1 for _ in tokenize(r["Raw_Decay_Modes"]))
        summaries.append({"Nuclide":r["Nuclide"],"A":r["A"],"Z":r["Z"],"Source_Line":r["Source_Line"],
            "Half_Life":r["Half_Life"],"Raw_Decay_Modes":r["Raw_Decay_Modes"],
            "Raw_Channel_Count":raw_n,"Delayed_Beta_Channel_Count":len(delayed),
            "State_Feeding_Channel_Count":sum(1 for x in parsed if x.get("state_feeding")),
            "Unique_Quantified_Outcome_Count":len(groups),
            "Unique_Observed_Unknown_Outcome_Count":len({str(daughter(ch,r["A"],r["Z"])) for ch in unknown if daughter(ch,r["A"],r["Z"]) is not None}),
            "Expected_Unobserved_Channel_Count":len(unobserved),"Terminal_Channel_Count":sum(1 for x in parsed if str(x["outcome"]).startswith("TERMINAL:")),
            "Unparsed_Channel_Count":len(unparsed),"Selection_Status":status,"Selected_Outcome":selected,
            "Blockers":"|".join(blockers),"Candidate_Outcomes_JSON":json.dumps(grouped,ensure_ascii=False)})
    outdir.mkdir(exist_ok=True)
    def write_csv(path,rows):
        if not rows:return
        with path.open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    write_csv(outdir/"branch_channels_v4.csv",channel_rows)
    write_csv(outdir/"branch_selection_v4.csv",summaries)
    expected_channel_rows=sum(x["Raw_Channel_Count"] for x in summaries)
    raw_channel_rows=sum(1 for x in channel_rows if x["Operator"]!="derived")
    if raw_channel_rows!=expected_channel_rows:
        raise SystemExit(f"Channel ledger lost or duplicated raw tokens: {raw_channel_rows} rows vs {expected_channel_rows} token count")
    invalid_daughters=[]
    for row in channel_rows:
        outcome=row["Outcome"]
        m=re.fullmatch(r"\((\d+), (\d+)\)",outcome)
        if m:
            da,dz=int(m.group(1)),int(m.group(2))
            if da<=0 or dz<0 or dz>da:
                invalid_daughters.append((row["Nuclide"],row["Raw_Channel"],outcome))
    invalid_state_outcomes=[]
    for summary in summaries:
        for candidate in json.loads(summary["Candidate_Outcomes_JSON"]):
            m=re.fullmatch(r"STATE:(GS|M):\((\d+), (\d+)\)",candidate["outcome"])
            if m:
                da,dz=int(m.group(2)),int(m.group(3))
                if da<=0 or dz<0 or dz>da:
                    invalid_state_outcomes.append((summary["Nuclide"],candidate["outcome"]))
    if invalid_daughters:
        raise SystemExit(f"Physically invalid daughter A/Z mappings: {invalid_daughters[:10]}")
    if invalid_state_outcomes:
        raise SystemExit(f"Physically invalid state-specific daughter A/Z mappings: {invalid_state_outcomes[:10]}")
    report={"source_records":source_count,"unstable_ground_state_records":len(records),
        "parsed_channel_rows":len(channel_rows),"raw_channel_rows":raw_channel_rows,
        "derived_residual_rows":len(channel_rows)-raw_channel_rows,"summary_rows":len(summaries),
        "status_counts":dict(sorted(status_counts.items())),
        "raw_channel_count_total":sum(x["Raw_Channel_Count"] for x in summaries),
        "unparsed_channel_count_total":sum(x["Unparsed_Channel_Count"] for x in summaries),
        "records_with_review_required":sum(x["Selection_Status"]=="Review_Required" for x in summaries),
        "records_with_delayed_beta":sum(x["Delayed_Beta_Channel_Count"]>0 for x in summaries),
        "records_with_state_feeding":sum(x["State_Feeding_Channel_Count"]>0 for x in summaries),
        "records_with_beta_residual_review":sum("B-_residual:" in x["Blockers"] or "B+_residual:" in x["Blockers"] for x in summaries),
        "records_with_Bplus_EC_review":sum("Bplus_EC_eplus_relationship_review" in x["Blockers"] for x in summaries),
        "scope_note":"Channel-ledger and conservative branch-selection prototype. Quantified beta-delayed branches are subtracted from the appropriate B-/B+ parent intensity using NUBASE2020 section 2.5; beta-plus parent intensity may be aggregate B+, separate EC+B+, or measured EC/e+ components when the source supports that interpretation. Explicit gs/m daughter feeding splits are kept as distinct outcomes. Ambiguous component relations remain blocked. No decay chains are reconstructed.",
        "outputs":["branch_channels_v4.csv","branch_selection_v4.csv"]}
    (outdir/"branch_selection_v4_summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if len(summaries)!=3305: raise SystemExit(f"Expected 3305 unstable ground-state records, got {len(summaries)}")
    if any(x["Unparsed_Channel_Count"] for x in summaries): raise SystemExit("Unparsed channels remain; inspect v4 ledger")
if __name__=="__main__": main()
