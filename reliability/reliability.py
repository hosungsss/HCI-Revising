"""Recompute Table 8 (pre-consensus inter-coder agreement) from the anonymized inputs in this folder.

usage: python reliability.py            (run inside the reliability/ folder)
Inputs : screening50_precensus.csv, fulltext18_precensus_long.csv
Output : table8_reproduced.csv
Needs  : Python 3.10+, numpy, pandas
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def agreement(x, y):
    return float(np.mean(np.asarray(x) == np.asarray(y)))


def cohen_kappa(x, y):
    x, y = np.asarray(x), np.asarray(y)
    cats = np.unique(np.r_[x, y])
    po = np.mean(x == y)
    pe = sum(np.mean(x == c) * np.mean(y == c) for c in cats)
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def gwet_ac1(x, y):
    x, y = np.asarray(x), np.asarray(y)
    cats = np.unique(np.r_[x, y])
    q = len(cats)
    po = np.mean(x == y)
    pi = [(np.mean(x == c) + np.mean(y == c)) / 2 for c in cats]
    pe = sum(p * (1 - p) for p in pi) / (q - 1)
    return float((po - pe) / (1 - pe))


def weighted_kappa(x, y, levels, power):
    x, y = np.asarray(x, float), np.asarray(y, float)
    k = len(levels)
    idx = {v: i for i, v in enumerate(levels)}
    obs = np.zeros((k, k))
    for a, b in zip(x, y):
        obs[idx[a], idx[b]] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(1), obs.sum(0))
    w = np.array([[abs(i - j) ** power for j in range(k)] for i in range(k)]) / (k - 1) ** power
    return float(1 - (w * obs).sum() / (w * exp).sum())


def icc21(a, b):
    X = np.c_[a, b].astype(float)
    n, k = X.shape
    gm = X.mean()
    msr = k * ((X.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((X.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((X - X.mean(1, keepdims=True) - X.mean(0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))


def kripp_alpha_interval(a, b):
    v = np.r_[a, b].astype(float)
    pairs = np.c_[a, b].astype(float)
    do = np.mean((pairs[:, 0] - pairs[:, 1]) ** 2)
    n = len(v)
    de = sum((vi - vj) ** 2 for i, vi in enumerate(v) for j, vj in enumerate(v) if i != j) / (n * (n - 1))
    return float(1 - do / de)


def main():
    out = []
    s = pd.read_csv(HERE / "screening50_precensus.csv")
    a, b = s.coder1_decision.str[:7], s.coder2_decision.str[:7]
    out.append(dict(sample="screening 50", item="include/exclude", n=len(s), agree=agreement(a, b),
                    kappa=cohen_kappa(a, b), ac1=gwet_ac1(a, b)))
    f = pd.read_csv(HERE / "fulltext18_precensus_long.csv", dtype=str).fillna("")
    wide1 = f.pivot(index="paper_id", columns="variable", values="coder1")
    wide2 = f.pivot(index="paper_id", columns="variable", values="coder2")
    cat_items = ["study_design", "directness", "q2_nr_flag", "ind_tech", "ind_subj_wl", "ind_physio",
                 "ind_psych", "ind_perf", "ind_clin"]
    for v in cat_items:
        x, y = wide1[v], wide2[v]
        out.append(dict(sample="full text 18", item=v, n=len(x), agree=agreement(x, y),
                        kappa=cohen_kappa(x, y), ac1=gwet_ac1(x, y)))
    dom = ["q1_design", "q2_sample", "q3_comparator", "q4_objective", "q5_clinical_ext", "q6_reporting"]
    for v in dom:
        x, y = wide1[v].astype(float), wide2[v].astype(float)
        out.append(dict(sample="full text 18", item=v, n=len(x), agree=agreement(x, y),
                        kappa=cohen_kappa(x, y), wkappa_linear=weighted_kappa(x, y, [0, 1, 2], 1),
                        wkappa_quadratic=weighted_kappa(x, y, [0, 1, 2], 2)))
    for label, cols in [("total_6domain", dom), ("total_5domain_no_design", dom[1:])]:
        t1 = wide1[cols].astype(float).sum(axis=1)
        t2 = wide2[cols].astype(float).sum(axis=1)
        out.append(dict(sample="full text 18", item=label, n=len(t1), agree=agreement(t1, t2),
                        icc21=icc21(t1, t2), kripp_alpha_interval=kripp_alpha_interval(t1, t2)))
    res = pd.DataFrame(out)
    res.to_csv(HERE / "table8_reproduced.csv", index=False, encoding="utf-8-sig")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(res.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
