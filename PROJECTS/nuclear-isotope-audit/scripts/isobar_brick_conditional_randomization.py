#!/usr/bin/env python3
"""Conditional randomization test for isobar residual brick-grid alignment."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"PROJECTS/nuclear-isotope-audit"
INPUT=BASE/"outputs/isotope_cumulative_steps_clean.csv"
OUT=BASE/"outputs/isobar_brick_conditional_randomization.csv"
SUMMARY=BASE/"outputs/isobar_brick_conditional_randomization_summary.csv"
FIGURE=BASE/"outputs/isobar_brick_conditional_randomization.png"
REPORT=BASE/"reports/isobar_brick_conditional_randomization.md"
GRIDS=(0.008,0.016)
SEED=20261205

def as_bool(s):
    return s.astype(str).str.strip().str.lower().isin({"true","1","yes","y"})

def prepare():
    if not INPUT.exists(): raise SystemExit(f"Input file not found: {INPUT}")
    df=pd.read_csv(INPUT,encoding="utf-8-sig")
    required=["A","Z","N","Symbol","Quality_class","Ground_state_candidate","AME_match","AME_estimated_or_flagged","AME_mass_defect_u_from_binding"]
    missing=[c for c in required if c not in df.columns]
    if missing: raise SystemExit("Missing columns: "+", ".join(missing))
    for c in ["A","Z","N","AME_mass_defect_u_from_binding"]: df[c]=pd.to_numeric(df[c],errors="coerce")
    clean=df[df.Quality_class.astype(str).str.strip().str.lower().eq("clean") & as_bool(df.Ground_state_candidate) & as_bool(df.AME_match) & ~as_bool(df.AME_estimated_or_flagged)].dropna(subset=["A","Z","N","AME_mass_defect_u_from_binding"]).copy()
    clean["D"]=clean["AME_mass_defect_u_from_binding"]
    groups=[]; rows=[]
    for A,g in clean.groupby("A",sort=True):
        if len(g)<3 or g.Z.nunique()<3: continue
        g=g.sort_values(["Z","N"]).copy()
        x=g.Z.to_numpy(float); y=g.D.to_numpy(float); xc=x-x.mean(); q=xc/np.linalg.norm(xc)
        slope=float(np.dot(xc,y-y.mean())/np.dot(xc,xc)); intercept=float(y.mean()-slope*x.mean())
        r=y-(intercept+slope*x); r-=r.mean(); r-=q*np.dot(q,r); norm=float(np.linalg.norm(r))
        if norm<1e-15: continue
        groups.append({"A":int(A),"q":q,"n":len(r),"norm":norm})
        for j,(_,row) in enumerate(g.iterrows()):
            rows.append({"A":int(A),"Z":int(row.Z),"N":int(row.N),"Symbol":row.Symbol,"D":float(row.D),"slope":slope,"intercept":intercept,"R_isobar":float(r[j])})
    if not groups: raise SystemExit("No usable isobar groups.")
    return clean,groups,pd.DataFrame(rows)

def distance(v,b):
    p=np.mod(v,b)
    return np.minimum(p,b-p)

def random_null(groups,detail,nperm,rng):
    sums={b:np.zeros(nperm) for b in GRIDS}; n_total=len(detail)
    # Reconstruct observed residual norms in exactly the same A order.
    norm_by_A=detail.groupby("A")["R_isobar"].apply(lambda s:float(np.linalg.norm(s.to_numpy())))
    for g in groups:
        q=g["q"]; n=g["n"]; norm=norm_by_A.loc[g["A"]]
        v=rng.normal(size=(nperm,n))
        v-=v.mean(axis=1,keepdims=True)
        v-=(v@q)[:,None]*q[None,:]
        lengths=np.linalg.norm(v,axis=1); bad=lengths<1e-14
        while bad.any():
            k=int(bad.sum()); retry=rng.normal(size=(k,n)); retry-=retry.mean(axis=1,keepdims=True); retry-=(retry@q)[:,None]*q[None,:]
            rl=np.linalg.norm(retry,axis=1); ok=rl>=1e-14; idx=np.flatnonzero(bad)
            v[idx[ok]]=retry[ok]; lengths[idx[ok]]=rl[ok]; bad[idx[ok]]=False
        v*=(norm/lengths)[:,None]
        for b in GRIDS: sums[b]+=distance(v,b).sum(axis=1)
    return {b:sums[b]/n_total for b in GRIDS}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--permutations",type=int,default=9999)
    ap.add_argument("--seed",type=int,default=SEED)
    args=ap.parse_args()
    if args.permutations<999: raise SystemExit("Use at least 999 permutations; recommended 9999.")
    clean,groups,detail=prepare(); r=detail.R_isobar.to_numpy()
    observed={b:float(distance(r,b).mean()) for b in GRIDS}
    null=random_null(groups,detail,args.permutations,np.random.default_rng(args.seed))
    stats={}
    for b in GRIDS:
        mu=float(null[b].mean()); sd=float(null[b].std(ddof=1)); z=(observed[b]-mu)/sd
        p=(1+int(np.count_nonzero(null[b]<=observed[b])))/(args.permutations+1)
        stats[b]={"mean":mu,"sd":sd,"z":z,"p":p}
    z_null=[(null[b]-stats[b]["mean"])/stats[b]["sd"] for b in GRIDS]
    t_null=np.minimum(z_null[0],z_null[1]); t_obs=min(stats[b]["z"] for b in GRIDS)
    p_adj=(1+int(np.count_nonzero(t_null<=t_obs)))/(args.permutations+1)
    rows=[]
    for b in GRIDS:
        s=stats[b]
        rows.append({"grid_u":b,"n_residuals":len(detail),"n_A_groups":len(groups),"observed_mean_distance_u":observed[b],"conditional_null_mean_u":s["mean"],"conditional_null_sd_u":s["sd"],"standardized_effect_z":s["z"],"one_sided_empirical_p":s["p"],"familywise_adjusted_p_two_grids":p_adj,"permutations":args.permutations,"seed":args.seed})
        detail[f"distance_to_{b:.3f}u_grid"]=distance(r,b)
    detail.to_csv(OUT,index=False); pd.DataFrame(rows).to_csv(SUMMARY,index=False)
    fig,axes=plt.subplots(1,2,figsize=(13,5.2))
    for ax,b in zip(axes,GRIDS):
        ax.hist(null[b],bins=45,edgecolor="black",linewidth=.3)
        ax.axvline(observed[b],linestyle="--",linewidth=2,label=f"Observed {observed[b]:.6g} u")
        ax.axvline(null[b].mean(),linestyle=":",linewidth=2,label=f"Null mean {null[b].mean():.6g} u")
        ax.set_title(f"{b:.3f} u grid | p={stats[b]['p']:.4g}")
        ax.set_xlabel("Mean distance to nearest grid point (u)"); ax.set_ylabel("Randomized datasets"); ax.legend(fontsize=8); ax.grid(alpha=.2)
    fig.suptitle("Conditional randomization: preserve residual norm within each A"); fig.tight_layout()
    FIGURE.parent.mkdir(parents=True,exist_ok=True); fig.savefig(FIGURE,dpi=180,bbox_inches="tight"); plt.close(fig)
    lines=["# اختبار عشوائية مشروط لاصطفاف بواقي النظائر المتساوية A","",f"- المصدر: {INPUT.relative_to(ROOT)}؛ AME2020/NUBASE2020 دون تعديل.",f"- السجلات النظيفة بعد شروط الجودة والحالة الأرضية ومطابقة AME واستبعاد المقدّر: {len(clean)}.",f"- البواقي المستخدمة: {len(detail)} ضمن {len(groups)} مجموعة A.",f"- عدد المحاكاة: {args.permutations}؛ seed={args.seed}.","- البواقي هي عيب الكتلة المشتق من طاقة الربط بعد إزالة خط اتجاه Z داخل كل A.","","## بناء المرجع العشوائي","","داخل كل A، سُحبت متجهات عشوائية وأُسقطت على الفضاء المتعامد مع الثابت وZ المتمركز، ثم طُبّعت إلى طول متجه البواقي المرصود. يحافظ ذلك على عدد النظائر وتصميم Z ومجموع البواقي الصفري وعدم الارتباط الخطي مع Z ومجموع مربعات البواقي لكل A.","هذا اختبار شرطي يفترض اتجاهات متساوية الاحتمال داخل فضاء البواقي. لا يحافظ على مقدار كل باقٍ منفرد ولا يدخل عدم يقين قياس الكتلة؛ لذا فهو ليس نموذجاً كاملاً لأخطاء القياس أو البنية النووية.","","## النتائج","","| الشبكة | البعد المرصود (u) | متوسط العشوائي (u) | انحراف العشوائي (u) | Z المعياري | p أحادي الطرف | p مصحح للشبكتين |","|---:|---:|---:|---:|---:|---:|---:|"]
    for row in rows: lines.append(f'| {row["grid_u"]:.3f}u | {row["observed_mean_distance_u"]:.8f} | {row["conditional_null_mean_u"]:.8f} | {row["conditional_null_sd_u"]:.8f} | {row["standardized_effect_z"]:.3f} | {row["one_sided_empirical_p"]:.5f} | {p_adj:.5f} |')
    lines+=["", "p المصححة تستخدم إحصاء الحد الأدنى من Z المعياري عبر الشبكتين، لضبط اختيار الشبكة بعد رؤية النتائج.","Z سالبة تعني قرباً أكبر من متوسط المرجع العشوائي. لا يُعد ذلك دليلاً كافياً دون p المصححة وحجم الأثر وقيود الاختبار.","","## الملفات الناتجة","",f"- التفاصيل: {OUT.relative_to(ROOT)}",f"- الملخص: {SUMMARY.relative_to(ROOT)}",f"- الرسم: {FIGURE.relative_to(ROOT)}",f"- التقرير: {REPORT.relative_to(ROOT)}","","## إعادة التشغيل","", "التبعيات: numpy وpandas وmatplotlib.","python PROJECTS/nuclear-isotope-audit/scripts/isobar_brick_conditional_randomization.py --permutations 9999","","لم تُعدّل بيانات المصدر أو تعريف الطوبة، ولم يُشغّل GitHub Actions أو محرك المشروع."]
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(pd.DataFrame(rows).to_string(index=False)); print("Saved outputs and report.")

if __name__=="__main__": main()
