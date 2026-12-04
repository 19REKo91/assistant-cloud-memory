#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare AME2020 measured S2n increments with FRDM2012 predictions.

Inputs:
  outputs/ame2020_parsed.csv
  external data file frdm2012_masses.csv from
  https://github.com/unixtime/nucmass/blob/main/data/frdm2012_masses.csv

FRDM M_th is mass excess in MeV; AME mass excess is in keV.
Only pairs whose two AME endpoints are non-estimated are retained.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

MEV_PER_U = 931.49410242
NEUTRON_MASS_EXCESS_KEV = 8071.31806
NEUTRON_MASS_EXCESS_MEV = NEUTRON_MASS_EXCESS_KEV / 1000
SEED = 160016


def summarize(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    return {
        "n": int(len(x)),
        "mean": float(np.mean(x)),
        "median": float(np.median(x)),
        "q25": float(np.quantile(x, 0.25)),
        "q75": float(np.quantile(x, 0.75)),
        "mae_to_016": float(np.mean(np.abs(x - 0.016))),
        "within_001_of_016": int(np.sum(np.abs(x - 0.016) <= 0.001)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ame", default="outputs/ame2020_parsed.csv")
    parser.add_argument("--frdm", default="frdm2012_masses.csv")
    parser.add_argument("--out", default="outputs/frdm2012_vs_ame2020_nn_report.csv")
    args = parser.parse_args()

    ame = pd.read_csv(args.ame)
    frdm = pd.read_csv(args.frdm)
    ame_map = {(int(r.Z), int(r.AME_N)): r for r in ame.itertuples(index=False)}
    frdm_map = {(int(r.Z), int(r.N)): r for r in frdm.itertuples(index=False)}

    rows = []
    for (z, n), a0 in ame_map.items():
        a2 = ame_map.get((z, n + 2))
        f0 = frdm_map.get((z, n))
        f2 = frdm_map.get((z, n + 2))
        if a2 is None or f0 is None or f2 is None:
            continue
        if bool(a0.AME_mass_excess_estimated) or bool(a2.AME_mass_excess_estimated):
            continue

        s2n_ame_mev = (
            float(a0.AME_mass_excess_keV)
            + 2 * NEUTRON_MASS_EXCESS_KEV
            - float(a2.AME_mass_excess_keV)
        ) / 1000
        s2n_frdm_mev = (
            float(f0.M_th)
            + 2 * NEUTRON_MASS_EXCESS_MEV
            - float(f2.M_th)
        )
        rows.append({
            "Z": z, "N_start": n,
            "S2n_AME2020_MeV": s2n_ame_mev,
            "S2n_FRDM2012_MeV": s2n_frdm_mev,
            "deltaD_AME2020_u": s2n_ame_mev / MEV_PER_U,
            "deltaD_FRDM2012_u": s2n_frdm_mev / MEV_PER_U,
            "FRDM_minus_AME_u": (s2n_frdm_mev - s2n_ame_mev) / MEV_PER_U,
        })

    out = pd.DataFrame(rows)
    if out.empty:
        raise RuntimeError("No matched measured AME2020 / FRDM2012 pairs.")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False)

    obs = out["deltaD_AME2020_u"].to_numpy()
    pred = out["deltaD_FRDM2012_u"].to_numpy()
    diff = pred - obs
    rng = np.random.default_rng(SEED)
    boot = np.empty(5000)
    for i in range(len(boot)):
        boot[i] = np.median(rng.choice(diff, size=len(diff), replace=True))

    print("Matched measured pairs:", len(out))
    print("AME2020:", summarize(obs))
    print("FRDM2012:", summarize(pred))
    print("FRDM - AME:", summarize(diff))
    print("Correlation:", float(np.corrcoef(obs, pred)[0, 1]))
    print("Bootstrap 95% CI for median(FRDM-AME), u:",
          np.quantile(boot, [0.025, 0.975]).tolist())
    print("By starting neutron number:")
    bins = [
        ("N<20", out.N_start < 20),
        ("20<=N<50", (out.N_start >= 20) & (out.N_start < 50)),
        ("50<=N<82", (out.N_start >= 50) & (out.N_start < 82)),
        ("82<=N<126", (out.N_start >= 82) & (out.N_start < 126)),
        ("N>=126", out.N_start >= 126),
    ]
    for label, mask in bins:
        if mask.any():
            print(label, "n=", int(mask.sum()),
                  "AME median=", float(out.loc[mask, "deltaD_AME2020_u"].median()),
                  "FRDM median=", float(out.loc[mask, "deltaD_FRDM2012_u"].median()))


if __name__ == "__main__":
    main()
