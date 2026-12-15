# Telesurgery Digital Twin Interactivity & Cognitive Resource Allocation: Evidence Map & Verification Design

**원격 수술 제어 환경에서 디지털 트윈 상호작용성과 인지 자원 배분의 관계: 텔레프레즌스-플로 메커니즘의 근거 지도와 검증 설계 (보충 자료 및 재현 패키지)**

> **Double-Blind Peer Review Notice**: This repository provides anonymized supplementary datasets, reproducible Python analysis scripts, PRISMA 2020 search logs, and cryptographic audit trails for Manuscript ID `2026-00030` (*Journal of HCI Society of Korea*). All author names, coder identities, and institutional affiliations have been removed.

## 1. Repository Architecture & Workflow (구조도)

### 1.1 Reproducibility Pipeline (분석 및 재현 파이프라인)

```mermaid
flowchart TD
    A["04_search_and_prisma<br/>3DB 12개 검색식 & PRISMA 2020<br/>(1,533건 -> 중복제거 68 -> 60편 확정)"] --> B["05_audit_trail<br/>합의 전 블라인드 코딩 SHA-256 잠금<br/>(선정 50편 / 원문 18편)"]
    B --> C["02_code/01_cafe_instant_reliability_check.py<br/>독립 이중 코딩 신뢰도 검증<br/>(ICC(2,1)=0.937, 불일치 49건 100% 합의)"]
    C --> D["01_data/supplementary_dataset_OSF_GitHub_v2.csv<br/>최종 확정 N=60 정제 데이터셋 (28개 변수)"]
    D --> E["02_code/02_run_final_statistics_and_sensitivity_v2.py<br/>주통계 + 순환성 제거 민감도 + 100,000회 순열검정<br/>(seed=20261203)"]
    E --> F["03_results/final_stats_and_sensitivity_report_v2.xlsx<br/>8개 시트 통합 통계 리포트 자동 생성"]
```

### 1.2 Directory Structure (패키지 폴더 구조)

```text
HCI-Revising/
├── README.md                                          # 프로젝트 개요, 구조도, 데이터 사전, 재현 가이드
├── LICENSE                                            # 코드(MIT) + 데이터·문서(CC-BY-4.0) 이중 라이선스
├── .gitignore                                         # 비공개 초안(*PRIVATE*), 백업, OS 임시파일 제외
├── 01_data/
│   └── supplementary_dataset_OSF_GitHub_v2.csv        # 최종 확정 60편(S01-S60) 공개 데이터셋 (UTF-8-SIG)
├── 02_code/
│   ├── 01_cafe_instant_reliability_check.py           # 합의 전 이중 코딩 신뢰도(ICC, Kappa, AC1/AC2, Alpha) 산출
│   ├── 02_run_final_statistics_and_sensitivity_v2.py  # 본문 4.1-4.5절 주통계·민감도·15쌍 순열검정 통합 스크립트
│   └── requirements.txt                               # Python 의존성 패키지 명세
├── 03_results/
│   └── final_stats_and_sensitivity_report_v2.xlsx     # 8개 시트 최종 통계·민감도·정합성 검증 리포트
├── 04_search_and_prisma/
│   ├── 01_PRISMA_final_60_summary.xlsx                # PRISMA 2020 3DB 단계별 집계 및 최종 60편 편입표
│   └── 02_3DB_search_queries_12.xlsx                  # PubMed·IEEE Xplore·ACM DL 12개 전체 검색식 로그
└── 05_audit_trail/
    └── SHA256SUMS_pre_consensus.txt                   # 합의 전 블라인드 초안 무결성 검증용 SHA-256 해시
```

## 2. File & Data Dictionary (파일별 상세 명세)

### 2.1 `01_data/supplementary_dataset_OSF_GitHub_v2.csv`
최종 편입 문헌 **60편(`S01`–`S60`)**의 서지 정보, 근거군, 연구설계, 6개 품질영역 점수, 표본 보고 구분, 6개 측정지표, 디지털 트윈 3요건 충족 여부 및 코딩 근거를 수록한 28개 열 테이블입니다.

| 변수 그룹 | 변수명 | 설명 및 값 범위 |
| :--- | :--- | :--- |
| **서지·출처** | `paper_id`, `citation`, `year`, `journal`, `db_source` | 문헌 ID(`S01`–`S60`), 인용, 출판연도, 학술지/학회, 출처 DB(`PubMed`, `IEEE`, `ACM`, `Hand_AdjHCI`) |
| **분류·직접성** | `evidence_group`, `study_design`, `directness` | 4개 근거군(`A_NetHaptic`, `B_RoboticWorkload`, `C_VRPresenceFlow`, `D_SurgicalDT`), 6개 연구설계(`ExpSim`, `ObsTechEval`, `PoCTechDev`, `ProspCtrlObs`, `ReviewPersp`, `RCT`), 직접성(`Direct`, `SurgDirect`, `AdjHCI`, `ConceptSec`) |
| **품질 평가 (0–2점)** | `q1_design`, `q2_sample`, `q3_comparator`, `q4_objective`, `q5_clinical_ext`, `q6_reporting` | 설계 강도, 표본 정보, 비교/통제군, 객관적 측정, 임상/외적 타당성, 통계·한계 보고 |
| **총점·등급** | `total_6domain`, `total_5domain_no_design`, `quality_grade` | 6영역 총점(0–12), `q1_design` 제외 5영역 민감도 총점(0–10), 품질 등급(`상대적으로 높음`≥8, `중간` 6–7, `낮음` 3–5, `매우 낮음`≤2) |
| **표본 보고 세부** | `q2_nr_flag` | `Reported`, `Partial`, `NR`(미보고), `NA_NonHuman`(비인간/고찰·개념검증) |
| **측정지표 (이진 0/1)** | `ind_tech`, `ind_subj_wl`, `ind_physio`, `ind_psych`, `ind_perf`, `ind_clin` | 기술/네트워크, 주관적 작업부하(NASA-TLX 등), 생체신호(EEG/HRV/fNIRS 등), 심리/실재감·플로, 과제수행, 임상결과 |
| **디지털 트윈 3요건** | `dt_digital_rep`, `dt_realtime_sync`, `dt_analytics_feedback` | D군(수술 DT) 대상 디지털 표현, 실시간 동기화, 분석·피드백 요건(0/1) |
| **코딩 근거** | `rationale` | 원문·초록 기반 채점 근거 및 페이지 메모 |

### 2.2 `02_code/` 분석 스크립트
- **`01_cafe_instant_reliability_check.py`**: 주저자(Coder 1)와 독립 제2코더(Coder 2)의 합의 전 블라인드 코딩 결과를 `paper_id` 기준으로 자동 매칭해 관찰일치율, Cohen's $\kappa$, Linear/Quadratic Weighted $\kappa$, Gwet's AC1/AC2, `ICC(2,1)` 95% CI, Krippendorff's $\alpha$를 산출하고 불일치 셀 목록을 추출합니다.
- **`02_run_final_statistics_and_sensitivity_v2.py`**: 단일 명령으로 4.1–4.5절 주통계, 순환성 제거 민감도 분석(5영역 총점 및 실증연구 49편 층화), 6개 측정지표 15쌍 공출현(Jaccard, $\phi$, Fisher 정확검정, 100,000회 Monte Carlo 순열검정, BH-FDR $q$)을 계산해 엑셀 리포트와 공개 CSV를 생성합니다.

### 2.3 `03_results/final_stats_and_sensitivity_report_v2.xlsx` (8개 시트)
1. `1_Main_and_Sensitivity`: 주통계(4.2–4.4절) 및 심사의견 4-2 순환성 제거 민감도 분석(Sens 1A/1B/2A/2B)
2. `2_PostHoc_Holm_Pairs`: 근거군(A–D) 간 Holm 보정 Mann-Whitney $U$ 쌍대비교 및 효과크기 $\vert{}r_{rb}\vert{}$
3. `3_Domain_Descriptives`: 6개 품질영역 기술통계($M$, $SD$, $Mdn$, IQR, 0점·2점 편수), Cronbach's $\alpha$, PCA 제1고유값, 수정 항목-총점 상관
4. `4_CoOccur_15Pairs_FDR`: 6개 측정지표 15쌍 공출현, Jaccard, $\phi$, Fisher $p$, 10만 회 순열검정 $p$, BH-FDR $q$
5. `5_Cluster_x_Indicators`: 근거군(A–D)별 6개 측정지표 분포 교차표
6. `6_Table6_Design_Audit`: 6개 연구설계 유형별 편수·비율·6영역/5영역 점수 정합성 검증표
7. `7_Cluster_Summary`: 4개 근거군별 편수·중앙값·IQR·평균 요약
8. `8_Sample_NR_Breakdown`: `q2_sample` 0점 문헌의 `NR` vs `NA_NonHuman` 분리 집계표

## 3. Summary of Verified Findings (주요 검증 결과, N = 60)

- **PRISMA 2020 문헌 선정**: 3개 DB(PubMed 903, IEEE Xplore 593, ACM DL 35) + 인접 수기검색 2건 = 총 **1,533건** 식별 → 중복 **68건** 제거 → **1,465건** 제목·초록 선별 → **1,404건** 제외 → **61건** 원문 확보 시도(미확보 1건은 `S45`, DOI `10.3389/frobt.2021.735566`으로 대체) → 최종 **60편** 편입(A: 20, B: 16, C: 13, D: 11).
- **합의 전 이중 코딩 신뢰도**:
  - 6영역 총점 `ICC(2,1) = 0.937` (95% CI `[0.837, 0.976]`, $\alpha = 0.935$)
  - 5영역 총점(`q1_design` 제외) `ICC(2,1) = 0.919` (95% CI `[0.791, 0.970]`, $\alpha = 0.917$)
  - 개별 영역(`q1`–`q5`) Linear Weighted $\kappa = 0.663$–$0.870$ (Gwet's AC $0.847$–$0.901$); 11/11 지표 기준 통과
  - 불일치 49건(선정 12건 전원 `Exclude`, 원문 37건 중 제2코더 보수적 채택 24/37 = 64.9%) 100% 합의 완료
- **주통계 및 민감도 분석 (`seed = 20261203`, `n_perm = 100,000`)**:
  - **전체 품질**: 6영역 중앙값 `6.5` (IQR `5.0–8.0`), 평균 `6.30` (SD `2.68`), Cronbach's $\alpha = 0.702$, 제1고유값 `2.56` (설명분산 `42.7%`).
  - **근거군(A–D) 차이**: Kruskal-Wallis $H(3) = 12.27$, $p = 0.0065$, $\eta^2_H = 0.166$; 사후비교 A(`7.5`) vs D(`3.0`) $U = 180.5$, $\vert{}r_{rb}\vert{} = 0.641$, $p_{\text{Holm}} = 0.0198$ (B vs D $p_{\text{Holm}} = 0.0570$).
  - **직접성(Directness)**: $H(3) = 12.89$, $p = 0.0049$, $\eta^2_H = 0.177$; 서열 상관 $\rho = 0.163$, $p = 0.2122$.
  - **6영역 프로파일**: Friedman $\chi^2(5) = 62.60$, $p < 0.0001$, Kendall's $W = 0.209$ (평균 순: `q4` `1.60` > `q3` `1.15` > `q5` `0.98` > `q1` `0.97` > `q6` `0.88` > `q2` `0.72`).
  - **표본 정보(`q2_sample`) 0점 분해**: 0점 28편(46.7%) = `NA_NonHuman` 8편(13.3%) + `NR` 20편(33.3%); `Partial` 21편(35.0%); `Reported` 11편(18.3%).
  - **연도·다양성·설계유형**: 출판연도 $\rho = 0.032$ ($p = 0.8099$), 측정지표 다양성 $\rho = 0.540$ ($p < 0.0001$), 연구설계 $H(5) = 20.63$ ($p = 0.0010$, $\eta^2_H = 0.289$; `ExpSim` 30, `ObsTechEval` 11, `PoCTechDev` 7, `ProspCtrlObs` 6, `ReviewPersp` 4, `RCT` 2).
  - **순환성 제거 민감도 분석**: `q1_design` 제외 5영역 기준 설계유형 $H(5) = 17.92$ ($p = 0.0030$, $\eta^2_H = 0.239$), 근거군 $H(3) = 10.80$ ($p = 0.0128$, $\eta^2_H = 0.139$); 실증연구 층화(N=49) 시 근거군 $H(3) = 5.08$ ($p = 0.1658$), 설계유형 5영역 $H(3) = 4.91$ ($p = 0.1782$).
  - **측정지표 15쌍 공출현(BH-FDR $q < 0.05$)**: `ind_tech × ind_physio` (동시출현 2, Jaccard `0.048`, $\phi = -0.404$, $p_{\text{perm}} = 0.00244$, $q = 0.0183$) 및 `ind_tech × ind_psych` (동시출현 1, Jaccard `0.025`, $\phi = -0.400$, $p_{\text{perm}} = 0.00239$, $q = 0.0183$)만 유의한 부적 공출현(분절) 확인; `ind_physio × ind_psych` 동시출현 **0건**.

## 4. Quick Reproduction (재현 실행 방법)

Python 3.10 이상 환경에서 아래 명령어를 실행하면 `03_results/final_stats_and_sensitivity_report_v2.xlsx`의 8개 시트가 동일 난수 시드(`20261203`)로 100% 재현됩니다.

```bash
# 1. 의존성 설치
pip install -r 02_code/requirements.txt

# 2. 전체 통계·민감도·100,000회 순열검정 재현 실행
python 02_code/02_run_final_statistics_and_sensitivity_v2.py \
  --input 01_data/supplementary_dataset_OSF_GitHub_v2.csv \
  --outdir 03_results \
  --n_perm 100000 \
  --seed 20261203
```

## 5. Audit Trail Integrity (SHA-256 감사 추적)

합의 전 독립 블라인드 코딩 초안의 무결성은 합의 시점 이전에 산출된 SHA-256 해시(`05_audit_trail/SHA256SUMS_pre_consensus.txt`)로 봉인되어 있습니다.

```text
6d9bb4419a80e4cd9aa631d33e483e8c49851c087c3ad1f3a4d33273f035f7e1  01_제2코더용_선정50편_판정초안.xlsx
b92e303c970f1386124499d812d5db8d4d5b74e7a306f8e32daf993fac043707  02_제2코더용_원문18편_블라인드코딩_초안.xlsx
```

## 6. License

- **Source Code (`02_code/`)**: MIT License
- **Data, PRISMA Logs, and Statistical Outputs (`01_data/`, `03_results/`, `04_search_and_prisma/`, `05_audit_trail/`)**: CC-BY-4.0
