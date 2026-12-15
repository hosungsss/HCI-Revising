"""
02_cafe_instant_reliability_check.py
------------------------------------------------------------------------------
[카페 미팅 종료 10분 전(1:50~2:00) 현장 즉시 판정 & 불일치 추출 스크립트]

기능:
  1) 주저자 전체 원문 코딩 파일(coder1_raw.xlsx)과 제2코더 14편 블라인드 파일(coder2_fulltext_14_BLIND.xlsx)을
     paper_id 기준으로 자동 매칭합니다. (주저자 파일이 45+편 전체여도 14편만 자동 교집합 비교!)
  2) 선정 50편(screening_50_key_PRIVATE.xlsx vs coder2_screening_50_BLIND.xlsx)의
     합의 전 관찰일치율, Cohen's kappa, Gwet's AC1 즉시 산출
  3) 원문 14편의 합의 전 신뢰도 일체 즉시 산출:
     - 명목/이진(study_design, directness, 6개 측정지표, DT 3요건): 일치율, Cohen's kappa, Gwet's AC1
     - 6개 품질영역(q1~q6): 정확일치율, ±1일치율, Linear Weighted kappa(기준 >=.61), Quad Weighted kappa, Gwet's AC2
     - 총점(6영역 0-12 & 설계강도 제외 5영역 0-10): ICC(2,1) 95% CI(기준 >=.75), Krippendorff's alpha
  4) 카페 테이블에서 5분 만에 바로 합의할 수 있도록 불일치 셀만 터미널과 엑셀(cafe_instant_report.xlsx)에 출력!

사용법:
  python 01_scripts/02_cafe_instant_reliability_check.py ^
      --c1 coder1_raw.xlsx ^
      --c2 05_cafe_outputs/coder2_fulltext_14_BLIND.xlsx ^
      --screen_c1 05_cafe_outputs/screening_50_key_PRIVATE.xlsx ^
      --screen_c2 05_cafe_outputs/coder2_screening_50_BLIND.xlsx ^
      --outdir 05_cafe_outputs
------------------------------------------------------------------------------
"""

import argparse
import os
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import cohen_kappa_score
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def safe_kappa(y1, y2, weights=None):
    y1, y2 = np.asarray(y1), np.asarray(y2)
    if np.array_equal(y1, y2) or len(np.unique(np.concatenate([y1, y2]))) < 2:
        return 1.0
    v = cohen_kappa_score(y1, y2, weights=weights)
    return float(v) if not np.isnan(v) else 0.0


def gwet_ac1(y1, y2, cats=None):
    y1, y2 = np.asarray(y1, dtype=str), np.asarray(y2, dtype=str)
    cats = np.unique(np.concatenate([y1, y2])) if cats is None else np.asarray(cats, dtype=str)
    q = len(cats)
    if q < 2:
        return 1.0
    pa = np.mean(y1 == y2)
    pi = np.array([(np.mean(y1 == c) + np.mean(y2 == c)) / 2.0 for c in cats])
    pe = (1.0 / (q - 1.0)) * np.sum(pi * (1.0 - pi))
    return 1.0 if np.isclose(1.0 - pe, 0.0) else float((pa - pe) / (1.0 - pe))


def gwet_ac2_linear(y1, y2, levels=(0, 1, 2)):
    y1, y2 = np.asarray(y1, dtype=float), np.asarray(y2, dtype=float)
    levels = np.asarray(levels, dtype=float)
    q = len(levels)
    idx_map = {v: i for i, v in enumerate(levels)}
    w = np.array([[1.0 - abs(i - j) / (q - 1.0) for j in range(q)] for i in range(q)])
    pa = np.mean([w[idx_map[a], idx_map[b]] for a, b in zip(y1, y2)])
    pi = np.array([(np.mean(y1 == lv) + np.mean(y2 == lv)) / 2.0 for lv in levels])
    pe = (np.sum(w) / (q * (q - 1.0))) * np.sum(pi * (1.0 - pi))
    return 1.0 if np.isclose(1.0 - pe, 0.0) else float((pa - pe) / (1.0 - pe))


def kripp_alpha_interval(y1, y2):
    y1, y2 = np.asarray(y1, dtype=float), np.asarray(y2, dtype=float)
    if np.array_equal(y1, y2):
        return 1.0
    all_v = np.concatenate([y1, y2])
    d_obs = np.mean((y1 - y2) ** 2)
    m = len(all_v)
    d_exp = 2.0 * np.var(all_v, ddof=0) * (m / (m - 1.0))
    return 1.0 if np.isclose(d_exp, 0.0) else float(1.0 - d_obs / d_exp)


def icc_2_1(y1, y2, alpha=0.05):
    Y = np.column_stack([np.asarray(y1, dtype=float), np.asarray(y2, dtype=float)])
    n, k = Y.shape
    if np.allclose(Y[:, 0], Y[:, 1]):
        return 1.0, 1.0, 1.0
    gm = np.mean(Y)
    ss_r = k * np.sum((np.mean(Y, axis=1) - gm) ** 2)
    ss_c = n * np.sum((np.mean(Y, axis=0) - gm) ** 2)
    ss_e = np.sum((Y - gm) ** 2) - ss_r - ss_c
    ms_r, ms_c, ms_e = ss_r / (n - 1), ss_c / (k - 1), ss_e / ((n - 1) * (k - 1))
    denom = ms_r + (k - 1) * ms_e + (k / n) * (ms_c - ms_e)
    if np.isclose(denom, 0.0):
        return 1.0, 1.0, 1.0
    icc = (ms_r - ms_e) / denom
    fj = ms_c / ms_e if ms_e > 0 else 1.0
    vn = (k - 1) * (n - 1) * ((k * icc * fj + n * (1 + (k - 1) * icc) - k * icc) ** 2)
    vd = (n - 1) * (k ** 2) * (icc ** 2) * (fj ** 2) + (n * (1 + (k - 1) * icc) - k * icc) ** 2
    v = max(vn / vd if vd > 0 else (n - 1) * (k - 1), 1.0)
    f_l = stats.f.ppf(1 - alpha / 2, n - 1, v)
    f_u = stats.f.ppf(1 - alpha / 2, v, n - 1)
    ci_l = (n * (ms_r - f_l * ms_e)) / (f_l * (k * ms_c + (k * n - k - n) * ms_e) + n * ms_r)
    ci_u = (n * (f_u * ms_r - ms_e)) / (k * ms_c + (k * n - k - n) * ms_e + n * f_u * ms_r)
    return float(icc), float(max(-1.0, ci_l)), float(min(1.0, ci_u))


def load_sheet(path, preferred):
    if path.lower().endswith(".csv"):
        df = pd.read_csv(path)
    else:
        xl = pd.ExcelFile(path)
        sh = preferred if preferred in xl.sheet_names else xl.sheet_names[0]
        df = pd.read_excel(path, sheet_name=sh)
    id_col = "paper_id" if "paper_id" in df.columns else "record_id"
    df = df[df[id_col].notna()].copy()
    df[id_col] = df[id_col].astype(str).str.strip()
    df = df[~df[id_col].str.upper().str.startswith("EX")].reset_index(drop=True)
    return df


def save_cafe_report(rel_df, diff_df, out_path):
    wb = Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    zebra = PatternFill("solid", fgColor="F4F7FB")
    ok_fill = PatternFill("solid", fgColor="D1FAE5")
    warn_fill = PatternFill("solid", fgColor="FCE4D6")
    fail_fill = PatternFill("solid", fgColor="FEE2E2")
    in_fill = PatternFill("solid", fgColor="FFFBEB")
    hf = Font(name="Malgun Gothic", size=9.5, bold=True, color="FFFFFF")
    bf = Font(name="Malgun Gothic", size=9.2)
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws1 = wb.active; ws1.title = "Cafe_PreConsensus_Reliability"
    for c_i, col in enumerate(rel_df.columns, 1):
        c = ws1.cell(row=1, column=c_i, value=col)
        c.fill = navy; c.font = hf; c.border = border
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws1.row_dimensions[1].height = 28
    for r_i, row in enumerate(rel_df.itertuples(index=False), 2):
        for c_i, val in enumerate(row, 1):
            c = ws1.cell(row=r_i, column=c_i, value=val)
            c.font = bf; c.border = border
            c.alignment = Alignment(horizontal="left" if c_i <= 2 else "center", vertical="center")
            if str(val).startswith("PASS"):
                c.fill = ok_fill
            elif str(val).startswith("CHECK"):
                c.fill = fail_fill
            elif r_i % 2 == 1:
                c.fill = zebra
    for col in ws1.columns:
        w = max(len(str(x.value or "")) for x in col)
        ws1.column_dimensions[col[0].column_letter].width = min(max(w + 4, 13), 36)
    ws1.freeze_panes = "A2"

    ws2 = wb.create_sheet("5Min_Consensus_Diff")
    for c_i, col in enumerate(diff_df.columns, 1):
        c = ws2.cell(row=1, column=c_i, value=col)
        c.fill = navy; c.font = hf; c.border = border
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws2.row_dimensions[1].height = 28
    for r_i, row in enumerate(diff_df.itertuples(index=False), 2):
        for c_i, val in enumerate(row, 1):
            c = ws2.cell(row=r_i, column=c_i, value="" if pd.isna(val) else val)
            c.font = bf; c.border = border
            c.alignment = Alignment(horizontal="left" if c_i in (2, 7, 8, 9) else "center", vertical="top", wrap_text=True)
            if c_i in (4, 5):
                c.fill = warn_fill
            elif c_i in (6, 9):
                c.fill = in_fill
            elif r_i % 2 == 1:
                c.fill = zebra
        ws2.row_dimensions[r_i].height = 26
    for i, w in enumerate([10, 24, 18, 15, 15, 16, 26, 26, 30][:len(diff_df.columns)], 1):
        ws2.column_dimensions[ws2.cell(row=1, column=i).column_letter].width = w
    ws2.freeze_panes = "A2"
    wb.save(out_path)


def main():
    p = argparse.ArgumentParser(description="카페 현장 10초 신뢰도 판정 및 5분 합의 불일치 추출기")
    p.add_argument("--c1", required=True, help="주저자 원문 코딩 파일 (전체 45+편 또는 14편)")
    p.add_argument("--c2", required=True, help="제2코더 원문 14편 블라인드 응답 파일")
    p.add_argument("--screen_c1", default=None, help="(선택) 주저자 선정 50편 정답 키")
    p.add_argument("--screen_c2", default=None, help="(선택) 제2코더 선정 50편 응답 파일")
    p.add_argument("--outdir", default="05_cafe_outputs", help="출력 폴더")
    args = p.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    recs, diffs = [], []

    # 1) Screening 50
    if args.screen_c1 and args.screen_c2 and os.path.exists(args.screen_c1) and os.path.exists(args.screen_c2):
        s1 = load_sheet(args.screen_c1, "Screening_50")
        s2 = load_sheet(args.screen_c2, "Screening_50")
        d1 = "coder1_decision" if "coder1_decision" in s1.columns else "coder_decision"
        d2 = "coder_decision" if "coder_decision" in s2.columns else "coder2_decision"
        sm = pd.merge(s1[["record_id", "title", d1]], s2[["record_id", d2]], on="record_id", suffixes=("_c1", "_c2"))
        y1 = sm[d1].astype(str).str.strip().str.capitalize()
        y2 = sm[d2].astype(str).str.strip().str.capitalize()
        obs, kap, ac1 = float(np.mean(y1 == y2)), safe_kappa(y1, y2), gwet_ac1(y1, y2, ["Include", "Exclude"])
        recs.append({
            "Stage": "1. Screening (50)",
            "Variable": "Include vs Exclude",
            "N": len(sm),
            "Exact_%": round(obs * 100, 1),
            "Within1_%": "-",
            "Kappa_or_LinW": round(kap, 3),
            "QuadW": "-",
            "Gwet_AC": round(ac1, 3),
            "ICC_Alpha": "-",
            "Cafe_Status": "PASS (>=.61)" if kap >= 0.61 else "CHECK",
        })
        for r in sm[y1 != y2].itertuples():
            diffs.append({
                "paper_id": r.record_id, "citation_or_title": str(r.title)[:50],
                "variable": "screening_decision", "coder1_val": getattr(r, d1), "coder2_val": getattr(r, d2),
                "consensus_val": "", "coder1_rationale": "", "coder2_rationale": "", "consensus_note": ""
            })

    # 2) Full-text 14 (automatic intersection with Coder 1)
    c1 = load_sheet(args.c1, "FullText_Coding")
    c2 = load_sheet(args.c2, "FullText_Coding")
    c2 = c2[c2["q1_design"].notna() | c2["study_design"].notna()].copy()
    m = pd.merge(c1, c2, on="paper_id", suffixes=("_c1", "_c2"))
    if len(m) == 0:
        raise ValueError("Coder 1과 Coder 2 파일 간 일치하는 paper_id가 없습니다.")

    nom_cols = [
        ("study_design", "Nominal"), ("directness", "Nominal"), ("q2_nr_flag", "Nominal"),
        ("ind_tech", "Binary"), ("ind_subj_wl", "Binary"), ("ind_physio", "Binary"),
        ("ind_psych", "Binary"), ("ind_perf", "Binary"), ("ind_clin", "Binary"),
        ("dt_digital_rep", "Nominal"), ("dt_realtime_sync", "Nominal"), ("dt_analytics_feedback", "Nominal"),
    ]
    ord_cols = ["q1_design", "q2_sample", "q3_comparator", "q4_objective", "q5_clinical_ext", "q6_reporting"]

    for col, sc in nom_cols:
        a, b = f"{col}_c1", f"{col}_c2"
        if a not in m.columns or b not in m.columns:
            continue
        sub = m[m[a].notna() & m[b].notna()].copy()
        if len(sub) == 0:
            continue
        if sc == "Binary":
            y1 = pd.to_numeric(sub[a], errors="coerce").fillna(0).astype(int).astype(str).to_numpy()
            y2 = pd.to_numeric(sub[b], errors="coerce").fillna(0).astype(int).astype(str).to_numpy()
            cats = ["0", "1"]
        else:
            y1 = sub[a].astype(str).str.strip().to_numpy()
            y2 = sub[b].astype(str).str.strip().to_numpy()
            cats = None
        obs, kap, ac1 = float(np.mean(y1 == y2)), safe_kappa(y1, y2), gwet_ac1(y1, y2, cats)
        st = "PASS (>=.61)" if kap >= 0.61 else ("PASS_AC1 (Skewed)" if ac1 >= 0.61 and obs >= 0.80 else "CHECK")
        recs.append({
            "Stage": f"2. Full-Text ({len(m)})", "Variable": col, "N": len(sub),
            "Exact_%": round(obs * 100, 1), "Within1_%": "-", "Kappa_or_LinW": round(kap, 3),
            "QuadW": "-", "Gwet_AC": round(ac1, 3), "ICC_Alpha": "-", "Cafe_Status": st
        })
        for pos, idx in enumerate(sub.index):
            if y1[pos] != y2[pos]:
                diffs.append({
                    "paper_id": sub.loc[idx, "paper_id"],
                    "citation_or_title": sub.loc[idx, "citation_c1"] if "citation_c1" in sub.columns else "",
                    "variable": col, "coder1_val": y1[pos], "coder2_val": y2[pos], "consensus_val": "",
                    "coder1_rationale": sub.loc[idx, "rationale_c1"] if "rationale_c1" in sub.columns else "",
                    "coder2_rationale": sub.loc[idx, "rationale_c2"] if "rationale_c2" in sub.columns else "",
                    "consensus_note": ""
                })

    for col in ord_cols:
        a, b = f"{col}_c1", f"{col}_c2"
        if a not in m.columns or b not in m.columns:
            continue
        y1 = pd.to_numeric(m[a], errors="coerce").fillna(0).astype(int).to_numpy()
        y2 = pd.to_numeric(m[b], errors="coerce").fillna(0).astype(int).to_numpy()
        ex, w1 = float(np.mean(y1 == y2)), float(np.mean(np.abs(y1 - y2) <= 1))
        lwk, qwk, ac2 = safe_kappa(y1, y2, "linear"), safe_kappa(y1, y2, "quadratic"), gwet_ac2_linear(y1, y2)
        st = "PASS (wK>=.61)" if lwk >= 0.61 else ("PASS_AC2 (Skewed)" if ac2 >= 0.61 and ex >= 0.80 else "CHECK")
        recs.append({
            "Stage": f"3. Quality 0-2 ({len(m)})", "Variable": col, "N": len(m),
            "Exact_%": round(ex * 100, 1), "Within1_%": round(w1 * 100, 1),
            "Kappa_or_LinW": round(lwk, 3), "QuadW": round(qwk, 3), "Gwet_AC": round(ac2, 3),
            "ICC_Alpha": "-", "Cafe_Status": st
        })
        for idx in m.index[y1 != y2]:
            diffs.append({
                "paper_id": m.loc[idx, "paper_id"],
                "citation_or_title": m.loc[idx, "citation_c1"] if "citation_c1" in m.columns else "",
                "variable": col, "coder1_val": int(m.loc[idx, a]), "coder2_val": int(m.loc[idx, b]), "consensus_val": "",
                "coder1_rationale": m.loc[idx, "rationale_c1"] if "rationale_c1" in m.columns else "",
                "coder2_rationale": m.loc[idx, "rationale_c2"] if "rationale_c2" in m.columns else "",
                "consensus_note": ""
            })

    q6_1 = sum(pd.to_numeric(m[f"{c}_c1"], errors="coerce").fillna(0) for c in ord_cols)
    q6_2 = sum(pd.to_numeric(m[f"{c}_c2"], errors="coerce").fillna(0) for c in ord_cols)
    q5_1 = sum(pd.to_numeric(m[f"{c}_c1"], errors="coerce").fillna(0) for c in ord_cols[1:])
    q5_2 = sum(pd.to_numeric(m[f"{c}_c2"], errors="coerce").fillna(0) for c in ord_cols[1:])

    for lbl, s1, s2 in [("total_6domain (0-12)", q6_1, q6_2), ("total_5domain_no_q1 (0-10)", q5_1, q5_2)]:
        icc, lo, hi = icc_2_1(s1, s2)
        ka = kripp_alpha_interval(s1, s2)
        recs.append({
            "Stage": f"4. Total ({len(m)})", "Variable": lbl, "N": len(m),
            "Exact_%": round(float(np.mean(s1 == s2)) * 100, 1),
            "Within1_%": round(float(np.mean(np.abs(s1 - s2) <= 1)) * 100, 1),
            "Kappa_or_LinW": "-", "QuadW": "-", "Gwet_AC": "-",
            "ICC_Alpha": f"ICC={icc:.3f} [{lo:.3f},{hi:.3f}] | a={ka:.3f}",
            "Cafe_Status": "PASS (ICC>=.75)" if icc >= 0.75 else "CHECK (ICC<.75)"
        })

    rel_df = pd.DataFrame(recs)
    diff_df = pd.DataFrame(diffs) if diffs else pd.DataFrame(columns=[
        "paper_id", "citation_or_title", "variable", "coder1_val", "coder2_val",
        "consensus_val", "coder1_rationale", "coder2_rationale", "consensus_note"
    ])
    out_xlsx = os.path.join(args.outdir, "cafe_instant_reliability_and_diff.xlsx")
    save_cafe_report(rel_df, diff_df, out_xlsx)

    print("\n================ [카페 현장 10초 즉시 판정] 합의 전 신뢰도 결과 ================")
    print(rel_df[["Stage", "Variable", "Exact_%", "Kappa_or_LinW", "Gwet_AC", "ICC_Alpha", "Cafe_Status"]].to_string(index=False))
    print(f"\n[현장 5분 합의 대상] 불일치 셀 총 {len(diff_df)}건 -> {out_xlsx}")
    if len(diff_df) > 0:
        print("\n--- 지금 바로 테이블에서 합의할 불일치 목록 (상위 15건) ---")
        print(diff_df[["paper_id", "variable", "coder1_val", "coder2_val"]].head(15).to_string(index=False))


if __name__ == "__main__":
    main()
