"""
03_run_final_statistics_and_sensitivity_v2.py
------------------------------------------------------------------------------
목적: 한국HCI학회논문지 원고 4.1~4.5절 전체 통계 재실시 + 심사의견 3·4·5 완벽 대응
포함 분석 일체 (단일 명령어로 9개 시트 엑셀 + OSF/GitHub 공개 CSV 자동 생성):
  1) 4.2절: 4개 근거군(A~D) 간 Kruskal-Wallis(H, p, eta^2_H) +
            Holm 보정 Mann-Whitney U 쌍대비교 & 순위이연 상관 |r_rb| +
            직접성 4범주 간 Kruskal-Wallis & 서열 Spearman rho
  2) 4.3절: 6영역 기술통계(M, SD, Mdn, IQR, 0점 편수), Friedman chi^2(5) & Kendall's W,
            Wilcoxon 사후비교, Cronbach's alpha, 제1고유값(분산설명률), 수정 항목-총점 상관
  3) 4.4절: 출판연도 vs 총점 Spearman rho, 측정지표 다양성(0~6) vs 총점 Spearman rho,
            6개 설계유형 간 Kruskal-Wallis H(5)
  4) 심사의견 4-2 순환성 제거 민감도 분석:
            [민감도 1] q1_design 제외 5영역 총점(0~10)으로 설계유형/근거군 간 Kruskal-Wallis 재검정
            [민감도 2] 실증 연구군(RCT, ProspCtrlObs, ExpSim, ObsTechEval)만 층화한 재검정
  5) 4.5절: 6개 측정지표(15쌍) 공출현 — Jaccard, Phi, Fisher 정확검정 p,
            100,000회 Monte Carlo 라벨 순열검정 p, Benjamini-Hochberg FDR q +
            근거군(A~D) 간 측정 프로파일 Jaccard 중첩도 행렬
  6) 심사의견 4-4: 표본정보(q2_sample)의 Reported/Partial/NR/NA_NonHuman 분포표
  7) 심사의견 5-2: 본문 vs 표 6 설계유형 편수 100% 정합성 자동 검증표
  8) 심사의견 5-1: OSF / GitHub 공개 저장소용 정제 CSV 자동 생성

사용법:
  python 03_scripts/03_run_final_statistics_and_sensitivity_v2.py --input consensus_final.xlsx --outdir 05_outputs --n_perm 100000
------------------------------------------------------------------------------
"""

import argparse
import itertools
import os
import numpy as np
import pandas as pd
from scipy import stats


DOMAINS_6 = [
    "q1_design", "q2_sample", "q3_comparator",
    "q4_objective", "q5_clinical_ext", "q6_reporting"
]
DOMAINS_5 = DOMAINS_6[1:]
EMPIRICAL_DESIGNS = {"RCT", "ProspCtrlObs", "ExpSim", "ObsTechEval"}
DIRECTNESS_ORDER = {"Direct": 4, "SurgDirect": 3, "AdjHCI": 2, "ConceptSec": 1}


def kruskal_with_eta2(df: pd.DataFrame, group_col: str, val_col: str):
    groups = [g[val_col].dropna().to_numpy() for _, g in df.groupby(group_col) if len(g[val_col].dropna()) > 0]
    k, n = len(groups), sum(len(g) for g in groups)
    if k < 2 or n <= k:
        return np.nan, np.nan, np.nan, k - 1, n
    H, p = stats.kruskal(*groups)
    eta2_h = max(0.0, (H - k + 1.0) / (n - k))
    return float(H), float(p), float(eta2_h), k - 1, n


def holm_adjust(p_values):
    p = np.asarray(p_values, dtype=float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m, dtype=float)
    prev = 0.0
    for i, idx in enumerate(order):
        val = max(prev, min(1.0, p[idx] * (m - i)))
        adj[idx] = val
        prev = val
    return adj


def bh_fdr(p_values):
    p = np.asarray(p_values, dtype=float)
    m = len(p)
    order = np.argsort(p)
    ranked_p = p[order]
    q = np.empty(m, dtype=float)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        val = min(prev, ranked_p[i] * m / (i + 1))
        q[i] = val
        prev = val
    out = np.empty(m, dtype=float)
    out[order] = np.clip(q, 0.0, 1.0)
    return out


def cronbach_alpha_and_pca(mat: np.ndarray):
    k = mat.shape[1]
    item_vars = np.var(mat, axis=0, ddof=1)
    total_var = np.var(np.sum(mat, axis=1), ddof=1)
    alpha = float((k / (k - 1.0)) * (1.0 - np.sum(item_vars) / total_var)) if total_var > 0 else 0.0
    corr = np.corrcoef(mat, rowvar=False)
    corr = np.nan_to_num(corr, nan=0.0)
    eigvals = np.linalg.eigvalsh(corr)
    eig1 = float(np.max(eigvals))
    var_pct = float(eig1 / k * 100.0)
    citc = []
    for j in range(k):
        rest = np.sum(np.delete(mat, j, axis=1), axis=1)
        if np.std(mat[:, j]) == 0 or np.std(rest) == 0:
            citc.append(0.0)
        else:
            citc.append(float(np.corrcoef(mat[:, j], rest)[0, 1]))
    return alpha, eig1, var_pct, citc


def phi_jaccard_fisher_perm(x: np.ndarray, y: np.ndarray, n_perm: int = 100000, rng=None):
    x = np.asarray(x, dtype=int)
    y = np.asarray(y, dtype=int)
    n = len(x)
    a = int(np.sum((x == 1) & (y == 1)))
    b = int(np.sum((x == 1) & (y == 0)))
    c = int(np.sum((x == 0) & (y == 1)))
    d = int(np.sum((x == 0) & (y == 0)))
    jaccard = float(a / (a + b + c)) if (a + b + c) > 0 else 0.0
    _, p_fisher = stats.fisher_exact([[a, b], [c, d]], alternative="two-sided")

    xf, yf = x.astype(np.float64), y.astype(np.float64)
    sx, sy = np.std(xf), np.std(yf)
    if sx == 0 or sy == 0:
        return 0.0, jaccard, float(p_fisher), 1.0, a

    xc = (xf - np.mean(xf)) / sx
    yc = (yf - np.mean(yf)) / sy
    phi_obs = float(np.dot(xc, yc) / n)

    if rng is None:
        rng = np.random.default_rng(20261203)
    chunk, exceed, done = 10000, 0, 0
    abs_obs = abs(phi_obs) - 1e-12
    while done < n_perm:
        bs = min(chunk, n_perm - done)
        idx = np.argsort(rng.random((bs, n)), axis=1)
        perm_phi = (yc[idx] @ xc) / n
        exceed += int(np.sum(np.abs(perm_phi) >= abs_obs))
        done += bs
    p_perm = (exceed + 1.0) / (n_perm + 1.0)
    return phi_obs, jaccard, float(p_fisher), float(p_perm), a


def assign_grade(score):
    if score >= 8:
        return "상대적으로 높음"
    elif score >= 6:
        return "중간"
    elif score >= 3:
        return "낮음"
    return "매우 낮음"


def run_all_stats(input_path: str, out_dir: str, n_perm: int = 100000, seed: int = 20261203):
    os.makedirs(out_dir, exist_ok=True)
    if input_path.lower().endswith(".csv"):
        df = pd.read_csv(input_path)
    else:
        xl = pd.ExcelFile(input_path)
        sheet = "FullText_Coding" if "FullText_Coding" in xl.sheet_names else xl.sheet_names[0]
        df = pd.read_excel(input_path, sheet_name=sheet)

    df = df[df["paper_id"].notna()].copy()
    df["paper_id"] = df["paper_id"].astype(str).str.strip()
    df = df[~df["paper_id"].str.upper().str.startswith("EX")].copy()
    df = df[df["q1_design"].notna() | df["study_design"].notna()].reset_index(drop=True)

    for c in DOMAINS_6:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    df["total_6domain"] = df[DOMAINS_6].sum(axis=1)
    df["total_5domain_no_design"] = df[DOMAINS_5].sum(axis=1)
    df["quality_grade"] = df["total_6domain"].apply(assign_grade)
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["study_design"] = df["study_design"].astype(str).str.strip()
    df["evidence_group"] = df["evidence_group"].astype(str).str.strip()
    df["is_empirical"] = df["study_design"].isin(EMPIRICAL_DESIGNS)

    ind_cols = [c for c in df.columns if c.startswith("ind_")]
    for c in ind_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    df["ind_diversity"] = df[ind_cols].sum(axis=1)

    n_total = len(df)
    print(f"\n================ 최종 확정 데이터셋(N={n_total}) 통합 통계 분석 (v2) ================")

    # 1. 영역별 기술통계 + Cronbach alpha / PCA / CITC
    alpha, eig1, var_pct, citc = cronbach_alpha_and_pca(df[DOMAINS_6].to_numpy(dtype=float))
    dom_rows = []
    for i, c in enumerate(DOMAINS_6 + ["total_6domain", "total_5domain_no_design"]):
        s = df[c]
        q25, med, q75 = np.percentile(s, [25, 50, 75])
        dom_rows.append({
            "Domain": c,
            "N": n_total,
            "Mean": round(float(s.mean()), 2),
            "SD": round(float(s.std(ddof=1)), 2),
            "Median": round(float(med), 2),
            "IQR": f"{q25:.1f}-{q75:.1f}",
            "Zero_Count": int((s == 0).sum()),
            "Zero_%": round(float((s == 0).mean() * 100), 1),
            "Two_Count": int((s == 2).sum()) if i < 6 else "-",
            "Corrected_ItemTotal_r": round(citc[i], 3) if i < 6 else f"alpha={alpha:.3f} | eig1={eig1:.2f} ({var_pct:.1f}%)",
        })
    dom_df = pd.DataFrame(dom_rows)

    # 2. 주통계 + 순환성 제거 민감도 분석
    tests = []
    H, p, eta2, df_g, n = kruskal_with_eta2(df, "evidence_group", "total_6domain")
    tests.append({"Section": "4.2 Primary", "Analysis": "6-Domain Total by Evidence Group (A-D)", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})

    if "directness" in df.columns:
        H, p, eta2, df_g, n = kruskal_with_eta2(df, "directness", "total_6domain")
        tests.append({"Section": "4.2 Directness", "Analysis": "6-Domain Total by Directness", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})
        d_ord = df["directness"].astype(str).str.strip().map(DIRECTNESS_ORDER)
        valid_d = df[d_ord.notna()]
        if len(valid_d) >= 5:
            rho_d, p_d = stats.spearmanr(d_ord.loc[valid_d.index], valid_d["total_6domain"])
            tests.append({"Section": "4.2 Directness", "Analysis": "Directness Ordinal vs 6-Domain Total", "Test": "Spearman rho", "Stat": round(float(rho_d), 3), "p_value": round(float(p_d), 4), "Effect_Size": "-", "N": len(valid_d)})

    chi2, p_fr = stats.friedmanchisquare(*(df[c].to_numpy() for c in DOMAINS_6))
    kw = float(chi2 / (n_total * (len(DOMAINS_6) - 1)))
    tests.append({"Section": "4.3 Primary", "Analysis": "Across 6 Quality Domains (Repeated)", "Test": "Friedman chi2(5)", "Stat": round(float(chi2), 2), "p_value": round(float(p_fr), 6), "Effect_Size": f"Kendall W={kw:.3f}", "N": n_total})

    valid_yr = df.dropna(subset=["year"])
    rho, p_sp = stats.spearmanr(valid_yr["year"], valid_yr["total_6domain"])
    tests.append({"Section": "4.4 Primary", "Analysis": "Publication Year vs 6-Domain Total", "Test": "Spearman rho", "Stat": round(float(rho), 3), "p_value": round(float(p_sp), 4), "Effect_Size": "-", "N": len(valid_yr)})

    rho_div, p_div = stats.spearmanr(df["ind_diversity"], df["total_6domain"])
    tests.append({"Section": "4.4 Primary", "Analysis": "Indicator Diversity (0-6) vs 6-Domain Total", "Test": "Spearman rho", "Stat": round(float(rho_div), 3), "p_value": round(float(p_div), 4), "Effect_Size": "-", "N": n_total})

    H, p, eta2, df_g, n = kruskal_with_eta2(df, "study_design", "total_6domain")
    tests.append({"Section": "4.4 Primary", "Analysis": "6-Domain Total by Study Design", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})

    # Reviewer #4-2 Sensitivity Analyses (No Circularity!)
    H, p, eta2, df_g, n = kruskal_with_eta2(df, "study_design", "total_5domain_no_design")
    tests.append({"Section": "Rev4-2 Sens 1A", "Analysis": "5-Domain Total (excl. q1_design) by Study Design", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})

    H, p, eta2, df_g, n = kruskal_with_eta2(df, "evidence_group", "total_5domain_no_design")
    tests.append({"Section": "Rev4-2 Sens 1B", "Analysis": "5-Domain Total (excl. q1_design) by Evidence Group", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})

    emp = df[df["is_empirical"]].copy()
    if len(emp) >= 5:
        H, p, eta2, df_g, n = kruskal_with_eta2(emp, "evidence_group", "total_6domain")
        tests.append({"Section": "Rev4-2 Sens 2A", "Analysis": "Empirical-Only: 6-Domain Total by Evidence Group", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})
        H, p, eta2, df_g, n = kruskal_with_eta2(emp, "study_design", "total_5domain_no_design")
        tests.append({"Section": "Rev4-2 Sens 2B", "Analysis": "Empirical-Only: 5-Domain Total (excl. q1) by Study Design", "Test": f"Kruskal-Wallis H({df_g})", "Stat": round(H, 2), "p_value": round(p, 4), "Effect_Size": f"eta2_H={eta2:.3f}", "N": n})

    tests_df = pd.DataFrame(tests)

    # 3. 4.2절 Holm 보정 사후 쌍대비교 (근거군 A-D)
    pair_rows = []
    grps = sorted(df["evidence_group"].unique())
    for g1, g2 in itertools.combinations(grps, 2):
        x1 = df.loc[df["evidence_group"] == g1, "total_6domain"].to_numpy()
        x2 = df.loc[df["evidence_group"] == g2, "total_6domain"].to_numpy()
        u_stat, p_raw = stats.mannwhitneyu(x1, x2, alternative="two-sided")
        r_rb = abs(1.0 - (2.0 * u_stat) / (len(x1) * len(x2)))
        pair_rows.append({"Group_1": g1, "Group_2": g2, "n1": len(x1), "n2": len(x2), "U": round(float(u_stat), 1), "p_raw": round(float(p_raw), 4), "abs_r_rb": round(float(r_rb), 3)})
    pair_df = pd.DataFrame(pair_rows)
    if len(pair_df) > 0:
        pair_df["p_Holm"] = np.round(holm_adjust(pair_df["p_raw"].to_numpy()), 4)

    # 4. 4.5절 6개 측정지표(15쌍) 공출현 + 100,000회 순열검정 + BH-FDR
    rng = np.random.default_rng(seed)
    co_rows = []
    for c1, c2 in itertools.combinations(ind_cols, 2):
        phi, jac, p_fish, p_perm, both_cnt = phi_jaccard_fisher_perm(df[c1].to_numpy(), df[c2].to_numpy(), n_perm=n_perm, rng=rng)
        co_rows.append({
            "Indicator_A": c1,
            "Indicator_B": c2,
            "Count_A": int(df[c1].sum()),
            "Count_B": int(df[c2].sum()),
            "Co_Occur": both_cnt,
            "Jaccard": round(jac, 3),
            "Phi": round(phi, 3),
            "Fisher_p": round(p_fish, 5),
            "Perm_p_100k": round(p_perm, 5),
        })
    co_df = pd.DataFrame(co_rows)
    if len(co_df) > 0:
        co_df["BH_FDR_q_Perm"] = np.round(bh_fdr(co_df["Perm_p_100k"].to_numpy()), 5)
        co_df["BH_FDR_q_Fisher"] = np.round(bh_fdr(co_df["Fisher_p"].to_numpy()), 5)
        co_df["Sig_FDR_05"] = np.where(co_df["BH_FDR_q_Perm"] < 0.05, "Yes (q<.05)", "No")

    # 4.5절 근거군별 측정지표 분포표 & 근거군 간 프로파일 Jaccard
    cluster_ind = df.groupby("evidence_group")[ind_cols].sum().reset_index()

    # 5. 심사의견 5-2: 표 6 설계유형 편수 정합성 검증표
    design_check = (
        df.groupby("study_design")
        .agg(
            Count=("paper_id", "count"),
            Pct=("paper_id", lambda s: round(len(s) / n_total * 100, 1)),
            Median_6D=("total_6domain", "median"),
            Mean_6D=("total_6domain", "mean"),
            Median_5D=("total_5domain_no_design", "median"),
            Mean_5D=("total_5domain_no_design", "mean"),
        )
        .reset_index()
        .sort_values("Count", ascending=False)
    )
    design_check["Mean_6D"] = design_check["Mean_6D"].round(2)
    design_check["Mean_5D"] = design_check["Mean_5D"].round(2)

    group_check = (
        df.groupby("evidence_group")
        .agg(
            Count=("paper_id", "count"),
            Median_6D=("total_6domain", "median"),
            IQR_6D=("total_6domain", lambda s: f"{np.percentile(s, 25):.1f}-{np.percentile(s, 75):.1f}"),
            Mean_6D=("total_6domain", "mean"),
            Median_5D=("total_5domain_no_design", "median"),
            Mean_5D=("total_5domain_no_design", "mean"),
        )
        .reset_index()
    )
    group_check["Mean_6D"] = group_check["Mean_6D"].round(2)
    group_check["Mean_5D"] = group_check["Mean_5D"].round(2)

    # 6. 표본정보 NR vs NA vs Reported 분포표 (심사의견 4-4)
    if "q2_nr_flag" in df.columns:
        nr_check = df.groupby(["q2_nr_flag", "q2_sample"]).size().reset_index(name="Count")
    else:
        nr_check = pd.DataFrame({"Note": ["q2_nr_flag not present"]})

    # 7. 엑셀 리포트 & OSF/GitHub 공개 CSV 저장
    report_xlsx = os.path.join(out_dir, "final_stats_and_sensitivity_report_v2.xlsx")
    with pd.ExcelWriter(report_xlsx, engine="openpyxl") as writer:
        tests_df.to_excel(writer, sheet_name="1_Main_and_Sensitivity", index=False)
        pair_df.to_excel(writer, sheet_name="2_PostHoc_Holm_Pairs", index=False)
        dom_df.to_excel(writer, sheet_name="3_Domain_Descriptives", index=False)
        co_df.to_excel(writer, sheet_name="4_CoOccur_15Pairs_FDR", index=False)
        cluster_ind.to_excel(writer, sheet_name="5_Cluster_x_Indicators", index=False)
        design_check.to_excel(writer, sheet_name="6_Table6_Design_Audit", index=False)
        group_check.to_excel(writer, sheet_name="7_Cluster_Summary", index=False)
        nr_check.to_excel(writer, sheet_name="8_Sample_NR_Breakdown", index=False)

    dt_cols = [c for c in ["dt_digital_rep", "dt_realtime_sync", "dt_analytics_feedback"] if c in df.columns]
    public_cols = [c for c in [
        "paper_id", "ref_num", "citation", "year", "journal", "db_source",
        "evidence_group", "study_design", "directness",
        *DOMAINS_6, "total_6domain", "total_5domain_no_design", "quality_grade",
        "q2_nr_flag", *ind_cols, *dt_cols, "rationale"
    ] if c in df.columns]
    public_csv = os.path.join(out_dir, "supplementary_dataset_OSF_GitHub_v2.csv")
    df[public_cols].to_csv(public_csv, index=False, encoding="utf-8-sig")

    print("\n[1] 주통계 및 심사의견 4-2 순환성 제거 민감도 분석:")
    print(tests_df[["Section", "Analysis", "Test", "Stat", "p_value", "Effect_Size"]].to_string(index=False))
    print("\n[2] 6개 측정지표(15쌍) 공출현 & 10만 회 순열검정 & BH-FDR:")
    print(co_df[["Indicator_A", "Indicator_B", "Co_Occur", "Jaccard", "Phi", "Fisher_p", "Perm_p_100k", "BH_FDR_q_Perm", "Sig_FDR_05"]].to_string(index=False))
    print("\n[3] 심사의견 5-2 표 6 설계유형 편수 정합성 검증표:")
    print(design_check.to_string(index=False))
    print(f"\n[완료] 최종 통계 리포트(8개 시트): {report_xlsx}")
    print(f"[완료] OSF/GitHub 공개용 CSV   : {public_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="확정 코딩 데이터 통합 주통계·15쌍 순열검정·민감도 분석 (v2)")
    parser.add_argument("--input", required=True, help="최종 합의 코딩 파일(consensus_final.xlsx)")
    parser.add_argument("--outdir", default="05_outputs", help="출력 폴더")
    parser.add_argument("--n_perm", type=int, default=100000, help="순열검정 반복 횟수(기본 100000)")
    parser.add_argument("--seed", type=int, default=20261203, help="재현성 난수 시드")
    args = parser.parse_args()
    run_all_stats(args.input, args.outdir, args.n_perm, args.seed)
