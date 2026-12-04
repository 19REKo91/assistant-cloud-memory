#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare HFB-24 and FRDM2012 two-neutron defect increments with AME2020.

HFB-24 source is the public BRUSLIB table. Its Mcal column is mass excess in MeV.
AME2020 endpoints are restricted to measured (non-estimated) masses.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

MEV_PER_U = 931.49410242
MN_EXCESS_MEV = 8.07131806
MN_EXCESS_KEV = MN_EXCESS_MEV * 1000
HFB24_URL = "https://www.astro.ulb.ac.be/bruslib/nucdata/hfb24-dat"
SEED = 160016


def summary(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    return {
        "n": int(len(x)), "mean": float(np.mean(x)),
        "median": float(np.median(x)),
        "q25": float(np.quantile(x, .25)),
        "q75": float(np.quantile(x, .75)),
        "mae_to_016": float(np.mean(np.abs(x - .016))),
        "within_001_of_016": int(np.sum(np.abs(x - .016) <= .001)),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ame", default="outputs/ame2020_parsed.csv")
    p.add_argument("--hfb24", default=None,
                   help="Local copy of BRUSLIB HFB-24 whitespace table; downloads if omitted.")
    p.add_argument("--frdm", default=None,
                   help="Optional FRDM2012 CSV with Z,N,M_th columns.")
    p.add_argument("--out", default="outputs/hfb24_frdm2012_vs_ame2020.csv")
    args = p.parse_args()

    ame = pd.read_csv(args.ame)
    if args.hfb24:
        hfb = pd.read_csv(args.hfb24, sep=r"\\s+", skiprows=3, header=None,
                          names=["Z", "A", "bet2", "bet4", "Rch", "Edef",
                                 "Sn", "Sp", "Qbet", "Mcal", "Mexp_Mcal",
                                 "Jexp", "Jth", "Pexp", "Pth"])
    else:
        hfb = pd.read_csv(HFB24_URL, sep=r"\\s+", skiprows=3, header=None,
                          names=["Z", "A", "bet2", "bet4", "Rch", "Edef",
                                 "Sn", "Sp", "Qbet", "Mcal", "Mexp_Mcal",
                                 "Jexp", "Jth", "Pexp", "Pth"])
    hfb["N"] = hfb["A"].astype(int) - hfb["Z"].astype(int)
    hmap = {(int(r.Z), int(r.N)): float(r.Mcal)
            for r in hfb.itertuples(index=False)}
    amap = {(int(r.Z), int(r.AME_N)): r for r in ame.itertuples(index=False)}

    fmap = None
    if args.frdm:
        frdm = pd.read_csv(args.frdm)
        fmap = {(int(r.Z), int(r.N)): float(r.M_th)
                for r in frdm.itertuples(index=False)}

    rows = []
    for (z, n), a0 in amap.items():
        a2, h0, h2 = amap.get((z, n + 2)), hmap.get((z, n)), hmap.get((z, n + 2))
        if a2 is None or h0 is None or h2 is None:
            continue
        if bool(a0.AME_mass_excess_estimated) or bool(a2.AME_mass_excess_estimated):
            continue
        s2n_ame = (float(a0.AME_mass_excess_keV) + 2 * MN_EXCESS_KEV
                   - float(a2.AME_mass_excess_keV)) / 1000
        s2n_hfb = h0 + 2 * MN_EXCESS_MEV - h2
        row = {"Z": z, "N_start": n,
               "S2n_AME2020_MeV": s2n_ame,
               "S2n_HFB24_MeV": s2n_hfb,
               "deltaD_AME2020_u": s2n_ame / MEV_PER_U,
               "deltaD_HFB24_u": s2n_hfb / MEV_PER_U}
        if fmap is not None and (z, n) in fmap and (z, n + 2) in fmap:
            s2n_fr = fmap[(z, n)] + 2 * MN_EXCESS_MEV - fmap[(z, n + 2)]
            row["deltaD_FRDM2012_u"] = s2n_fr / MEV_PER_U
        rows.append(row)

    out = pd.DataFrame(rows)
    if out.empty:
        raise RuntimeError("No common measured AME2020 / HFB-24 pairs.")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False)

    obs, h24 = out.deltaD_AME2020_u.to_numpy(), out.deltaD_HFB24_u.to_numpy()
    diff = h24 - obs
    rng = np.random.default_rng(SEED)
    boot = np.array([np.median(rng.choice(diff, size=len(diff), replace=True))
                     for _ in range(5000)])
    print("HFB24 table rows:", len(hfb), "matched measured pairs:", len(out))
    print("AME2020:", summary(obs))
    print("HFB24:", summary(h24))
    print("HFB24 - AME2020 (u):",
          {"mean": float(np.mean(diff)), "median": float(np.median(diff)),
           "mae": float(np.mean(np.abs(diff))),
           "rmse": float(np.sqrt(np.mean(diff ** 2))),
           "p95_abs": float(np.quantile(np.abs(diff), .95)),
           "median_bootstrap_95": np.quantile(boot, [.025, .975]).tolist()})
    print("Correlation AME/HFB24:", float(np.corrcoef(obs, h24)[0, 1]))
    if "deltaD_FRDM2012_u" in out:
        fr = out.deltaD_FRDM2012_u.to_numpy()
        print("FRDM2012:", summary(fr))
        print("Correlation AME/FRDM:", float(np.corrcoef(obs, fr)[0, 1]))
        print("HFB24 - FRDM2012 MAE (u):",
              float(np.mean(np.abs(h24 - fr))))
    print("By starting neutron number:")
    bins = [
        ("N<20", out.N_start < 20),
        ("20<=N<50", (out.N_start >= 20) & (out.N_start < 50)),
        ("50<=N<82", (out.N_start >= 50) & (out.N_start < 82)),
        ("82<=N<126", (out.N_start >= 82) & (out.N_start < 126)),
        ("N>=126", out.N_start >= 126),
    ]
    for name, mask in bins:
        if mask.any():
            print(name, "n=", int(mask.sum()),
                  "AME median=", float(out.loc[mask, "deltaD_AME2020_u"].median()),
                  "HFB24 median=", float(out.loc[mask, "deltaD_HFB24_u"].median()))


if __name__ == "__main__":
    main()
