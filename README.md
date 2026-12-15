# Telesurgery Digital Twin Interactivity & Cognitive Resource Allocation: Evidence Map & Verification Design

**원격 수술 제어 환경에서 디지털 트윈 상호작용성과 인지 자원 배분의 관계: 텔레프레즌스-플로 메커니즘의 근거 지도와 검증 설계 (보충 자료 및 재현 패키지)**

> **Double-Blind Peer Review Notice**: This repository provides anonymized supplementary datasets, reproducible Python analysis scripts, PRISMA 2020 search logs, and checksum records for Manuscript ID `2026-00030` (*Journal of HCI Society of Korea*). This package is intended for anonymous review; private coding worksheets are not included.

## 1. Repository Architecture & Workflow (구조도)

### 1.1 Reproducibility Pipeline (분석 및 재현 파이프라인)

```mermaid
flowchart TD
    A["04_search_and_prisma<br/>3개 DB · 검색식 12개<br/>1,533건 식별 → 중복 68건 제거 → 1,465건 선별"]
    B["합의 전 판정 비교<br/>제목·초록 50건 / 원문 코딩 18편"]
    C["합의 기록 49건<br/>선별: 포함 3건·제외 9건 / 원문 코딩: 37개 값"]
    D["01_data<br/>현행 분석 문헌 60편 · 28개 열"]
    E["02_code<br/>주통계·민감도·공출현 순열검정 100,000회"]
    F["03_results<br/>8개 시트 통계 보고서·재생성 CSV"]
    G["선별 포함 3건<br/>원문 기준 적격 2건 / 자료원 중복 검토 1건<br/>현행 60편 분석에는 미반영"]
    H["05_audit_trail<br/>합의 전 양식의 체크섬 기록"]
    A --> D
    B --> C
    H -.-> B
    C -->|"원문 코딩 합의값 대조"| D
    C -->|"선별 합의"| G
    D --> E --> F
```

### 1.2 Directory Structure (패키지 폴더 구조)

```text
HCI-Revising/
├── README.md                                          # 프로젝트 개요, 구조도, 데이터 사전, 재현 가이드
├── LICENSE                                            # 코드(MIT) + 데이터·문서(CC-BY-4.0) 이중 라이선스
├── .gitignore                                         # 비공개 초안(*PRIVATE*), 백업, OS 임시파일 제외
├── 01_data/
│   └── supplementary_dataset_OSF_GitHub_v2.csv        # 현행 분석 60편(S01-S60) 공개 데이터셋 (UTF-8-SIG)
├── 02_code/
│   ├── 01_cafe_instant_reliability_check.py           # 합의 전 이중 코딩 신뢰도(ICC, Kappa, AC1/AC2, Alpha) 산출
│   ├── 02_run_final_statistics_and_sensitivity_v2.py  # 본문 4장 주통계·민감도·§4.6 공출현 분석 스크립트
│   └── requirements.txt                               # Python 의존성 패키지 명세
├── 03_results/
│   └── final_stats_and_sensitivity_report_v2.xlsx     # 8개 시트 최종 통계·민감도·정합성 검증 리포트
├── 04_search_and_prisma/
│   ├── 01_PRISMA_final_60_summary.xlsx                # PRISMA 2020 검색·선별 집계 및 현행 60편 장부
│   └── 02_3DB_search_queries_12.xlsx                  # PubMed·IEEE Xplore·ACM DL 12개 전체 검색식 로그
└── 05_audit_trail/
    └── SHA256SUMS_pre_consensus.txt                   # 합의 전 코딩 양식의 SHA-256 체크섬 기록
```

## 2. File & Data Dictionary (파일별 상세 명세)

### 2.1 `01_data/supplementary_dataset_OSF_GitHub_v2.csv`
현행 분석에 사용한 문헌 **60편** (`S01`–`S60`)의 서지 정보, 근거군, 연구설계, 6개 품질영역 점수, 표본 보고 구분, 6개 측정지표, 디지털 트윈 3요건 충족 여부 및 코딩 근거를 수록한 28개 열 테이블입니다.

| 변수 그룹 | 변수명 | 설명 및 값 범위 |
| :--- | :--- | :--- |
| **서지·출처** | `paper_id`, `citation`, `year`, `journal`, `db_source` | 문헌 ID(`S01`–`S60`), 인용, 출판연도, 학술지/학회, 출처 DB(`PubMed`, `IEEE`, `ACM`, `Hand_AdjHCI`) |
| **분류·직접성** | `evidence_group`, `study_design`, `directness` | 4개 근거군(`A_NetHaptic`, `B_RoboticWorkload`, `C_VRPresenceFlow`, `D_SurgicalDT`), 6개 연구설계(`ExpSim`, `ObsTechEval`, `PoCTechDev`, `ProspCtrlObs`, `ReviewPersp`, `RCT`), 직접성(`Direct`, `SurgDirect`, `AdjHCI`, `ConceptSec`) |
| **품질 평가 (0–2점)** | `q1_design`, `q2_sample`, `q3_comparator`, `q4_objective`, `q5_clinical_ext`, `q6_reporting` | 설계 강도, 표본 정보, 비교/통제군, 객관적 측정, 임상/외적 타당성, 통계·한계 보고 |
| **총점·참고 등급** | `total_6domain`, `total_5domain_no_design`, `quality_grade` | 6영역 총점(0–12), `q1_design` 제외 5영역 민감도 총점(0–10). `quality_grade`는 최초 투고본 및 기존 CSV와의 호환을 위해 남긴 참고 열로, 개정 원고의 통계 검정과 본문 분석에는 사용하지 않습니다. |
| **표본 보고 세부** | `q2_nr_flag` | `Reported`, `Partial`, `NR`(미보고), `NA_NonHuman`(비인간/고찰·개념검증) |
| **측정지표 (이진 0/1)** | `ind_tech`, `ind_subj_wl`, `ind_physio`, `ind_psych`, `ind_perf`, `ind_clin` | 기술/네트워크, 주관적 작업부하(NASA-TLX 등), 생체신호(EEG/HRV/fNIRS 등), 심리/실재감·플로, 과제수행, 임상결과 |
| **디지털 트윈 3요건** | `dt_digital_rep`, `dt_realtime_sync`, `dt_analytics_feedback` | D군(수술 DT) 대상 디지털 표현, 실시간 동기화, 분석·피드백 요건(0/1) |
| **코딩 근거** | `rationale` | 원문·초록 기반 채점 근거 및 페이지 메모 |

### 2.2 `02_code/` 분석 스크립트
- **`01_cafe_instant_reliability_check.py`**: 두 코더의 합의 전 판정 기록을 식별자로 매칭해 관찰일치율, Cohen's κ, Linear/Quadratic Weighted κ, Gwet's AC1/AC2, `ICC(2,1)` 95% CI, Krippendorff's α를 산출하고 불일치 셀 목록을 추출합니다.
- **`02_run_final_statistics_and_sensitivity_v2.py`**: 단일 명령으로 원고 4장의 주통계, 순환성 제거 민감도 분석(5영역 총점 및 실증연구 49편 층화), §4.6의 6개 측정지표 15쌍 공출현(Jaccard, φ, Fisher 정확검정, 100,000회 Monte Carlo 순열검정, BH-FDR q)을 계산해 엑셀 리포트와 공개 CSV를 생성합니다.

### 2.3 `03_results/final_stats_and_sensitivity_report_v2.xlsx` (8개 시트)
1. `1_Main_and_Sensitivity`: 주통계(4.2–4.4절) 및 심사의견 4-2 순환성 제거 민감도 분석(Sens 1A/1B/2A/2B)
2. `2_PostHoc_Holm_Pairs`: 근거군(A–D) 간 Holm 보정 Mann-Whitney U 쌍대비교 및 효과크기 |r_rb|
3. `3_Domain_Descriptives`: 6개 품질영역 기술통계(M, SD, Mdn, IQR, 0점·2점 편수), Cronbach's α, PCA 제1고유값, 수정 항목-총점 상관
4. `4_CoOccur_15Pairs_FDR`: 6개 측정지표 15쌍 공출현, Jaccard, φ, Fisher p, 10만 회 순열검정 p, BH-FDR q
5. `5_Cluster_x_Indicators`: 근거군(A–D)별 6개 측정지표 분포 교차표
6. `6_Table6_Design_Audit`: 6개 연구설계 유형별 편수·비율·6영역/5영역 점수 정합성 검증표
7. `7_Cluster_Summary`: 4개 근거군별 편수·중앙값·IQR·평균 요약
8. `8_Sample_NR_Breakdown`: `q2_sample` 0점 문헌의 `NR` vs `NA_NonHuman` 분리 집계표

## 3. Summary of Verified Findings (주요 검증 결과, N = 60)

- **PRISMA 2020 문헌 선정**: 3개 DB(PubMed 903, IEEE Xplore 593, ACM DL 35) + 인접 수기검색 2건 = 총 **1,533건** 식별 → 중복 **68건** 제거 → **1,465건** 제목·초록 선별 → **1,404건** 제외 → **61건** 원문 확보 시도(미확보 1건은 `S45`, DOI `10.3389/frobt.2021.735566`으로 대체) → 현행 장부 **60편** 분석(A: 20, B: 16, C: 13, D: 11).
- **합의 전 이중 코딩 신뢰도**:
  - 6영역 총점: `ICC(2,1) = 0.937` (95% CI `[0.837, 0.976]`, α = `0.935`)
  - 5영역 총점(`q1_design` 제외): `ICC(2,1) = 0.919` (95% CI `[0.791, 0.970]`, α = `0.917`)
  - 개별 영역(`q1`–`q5`): Linear Weighted κ = `0.663`–`0.870` (Gwet's AC `0.847`–`0.901`)
  - 별도 신뢰도 지표: 제목·초록 선별 κ = `0.545`, 설계 유형 κ = `0.452`, 보고완전성 선형 가중 κ = `0.262`. 총점 ICC와 달리 이 세 지표는 본문에 제시한 기준(`0.61`)에 미달했습니다.
  - 불일치 49건 중 선별 12건은 **포함 3건·제외 9건**으로 합의했고, 원문 코딩 불일치 37개 값은 현행 장부와 일치했습니다. 선별 포함 3건은 현행 60편 분석에 넣지 않았습니다.
- **주통계 및 민감도 분석 (`seed = 20261203`, `n_perm = 100,000`)**:
  - **전체 품질**: 6영역 중앙값 `6.5` (IQR `5.0–8.0`), 평균 `6.30` (SD `2.68`), Cronbach's α = `0.702`, 제1고유값 `2.56` (설명분산 `42.7%`).
  - **근거군(A–D) 차이**: Kruskal-Wallis H(3) = `12.27`, p = `0.0065`, η²_H = `0.166`; 사후비교 A(`7.5`) vs D(`3.0`) U = `180.5`, |r_rb| = `0.641`, p_Holm = `0.0198` (B vs D p_Holm = `0.0570`).
  - **직접성(Directness)**: H(3) = `12.89`, p = `0.0049`, η²_H = `0.177`; 서열 상관 ρ = `0.163`, p = `0.2122`.
  - **6영역 프로파일**: Friedman χ²(5) = `62.60`, p < `0.0001`, Kendall's W = `0.209` (평균 순: `q4` `1.60` > `q3` `1.15` > `q5` `0.98` > `q1` `0.97` > `q6` `0.88` > `q2` `0.72`).
  - **표본 정보(`q2_sample`) 0점 분해**: 0점 28편(`46.7%`) = `NA_NonHuman` 8편(`13.3%`) + `NR` 20편(`33.3%`); `Partial` 21편(`35.0%`); `Reported` 11편(`18.3%`).
  - **연도·다양성·설계유형**: 출판연도 ρ = `0.032` (p = `0.8099`), 측정지표 다양성 ρ = `0.540` (p < `0.0001`), 연구설계 H(5) = `20.63` (p = `0.0010`, η²_H = `0.289`; `ExpSim` 30, `ObsTechEval` 11, `PoCTechDev` 7, `ProspCtrlObs` 6, `ReviewPersp` 4, `RCT` 2).
  - **순환성 제거 민감도 분석**: `q1_design` 제외 5영역 기준 설계유형 H(5) = `17.92` (p = `0.0030`, η²_H = `0.239`), 근거군 H(3) = `10.80` (p = `0.0128`, η²_H = `0.139`); 실증연구 층화(N = 49) 시 근거군 H(3) = `5.08` (p = `0.1658`), 설계유형 5영역 H(3) = `4.91` (p = `0.1782`).
  - **측정지표 15쌍 공출현(BH-FDR q < 0.05)**: `ind_tech × ind_physio` (동시출현 2, Jaccard `0.048`, φ = `-0.404`, p_perm = `0.00244`, q = `0.0183`) 및 `ind_tech × ind_psych` (동시출현 1, Jaccard `0.025`, φ = `-0.400`, p_perm = `0.00239`, q = `0.0183`)만 유의한 부적 공출현(분절) 확인; `ind_physio × ind_psych` 동시출현 **0건**.

## 4. Quick Reproduction (재현 실행 방법)

저장소 루트에서 Python 3.10 이상으로 실행합니다. 공개 CSV로 통계 워크북 8개 시트와 공개용 CSV를 다시 생성합니다. 기존 결과를 덮어쓰지 않도록 출력은 `reproduced_results/`에 저장합니다.

```bash
# 1. 의존성 설치
python -m pip install -r 02_code/requirements.txt

# 2. 전체 통계·민감도·100,000회 순열검정 재현 실행
python 02_code/02_run_final_statistics_and_sensitivity_v2.py \
  --input 01_data/supplementary_dataset_OSF_GitHub_v2.csv \
  --outdir reproduced_results \
  --n_perm 100000 \
  --seed 20261203
```

## 5. Audit Trail Integrity (SHA-256 감사 추적)

[체크섬 기록](05_audit_trail/SHA256SUMS_pre_consensus.txt)은 원본 양식과 파일의 바이트 일치 여부를 대조하기 위한 자료입니다. 해시만으로 코더에게 실제 전달된 자료, 열람 여부 또는 합의 전 판정의 독립성을 입증하지는 않습니다. 비공개 코딩 원본이 필요한 신뢰도 재계산은 §4의 공개 재현 명령 범위에 포함되지 않습니다.

## 6. License

- **Source Code (`02_code/`)**: MIT License
- **Data, PRISMA Logs, and Statistical Outputs (`01_data/`, `03_results/`, `04_search_and_prisma/`, `05_audit_trail/`)**: CC-BY-4.0

## 7. Alignment with the Revised Manuscript (개정 원고와의 대조)

| 원고 위치 | 이 저장소에서 확인할 수 있는 범위 |
| :--- | :--- |
| **§4.1–4.2 · 문헌 선정과 코딩** | 분석 단위는 현행 장부의 60편입니다. 선별 합의에서 포함으로 기록된 3건 중 2건은 원문 선정 기준에 부합했고, 1건은 기존 문헌과 공개 자료원을 공유해 별도 집계를 보류했습니다. 3건 모두 현재 공개된 60편 분석에는 포함하지 않았습니다. 제목·초록 선별 50건과 원문 코딩 18편은 서로 다른 신뢰도 점검 단위입니다. |
| **§3.2.5·§4.6 · 공출현 분석** | 원고의 Fisher 정확검정 후 BH 보정 결과는 두 쌍 모두 **q ≈ 0.020**입니다. 공개 워크북의 100,000회 순열검정 후 BH 보정 결과는 동일한 두 쌍에서 **q = 0.0183**입니다. 검정 방식에 따른 차이이며, 두 방법에서 유의한 쌍은 같습니다. |
| **부록 C · 심사의견 5번** | [공개 CSV](01_data/supplementary_dataset_OSF_GitHub_v2.csv)에서 문헌별 직접성·측정지표·영역 점수와 판정 근거를 확인할 수 있습니다. [통계 워크북](03_results/final_stats_and_sensitivity_report_v2.xlsx)과 §4의 명령은 현행 60편 분석의 재현용이며, 비공개 코딩 원본이나 후속 실험의 검정력 분석은 포함하지 않습니다. |
