# 원격수술과 디지털 트윈의 HCI 근거지도 · 심사용 재현자료

원고 v3.11과 분석자료 v3.10은 같은 수치를 사용합니다. 아래 자료는 문헌 단위 분석용입니다. 후속 실험의 가설과 실험 결과를 구분해 주십시오.

이 패키지는 최종 본문 분석에 사용한 **61편의 문헌 단위 코딩 자료**를 담습니다. 앞서 검토한 60편 장부나 최초 제출본의 45편 자료와는 별도 판본입니다. 이곳의 자료는 문헌 코딩이며 새로운 참가자 자료나 실험 결과가 아닙니다.

## 연구 구조도

### 1. 본 연구에서 수행한 신속 근거지도

```mermaid
flowchart TD
    db["PubMed · IEEE Xplore · ACM Digital Library<br/>검색식 12개 · 1,531건"] --> pool["인접 연구 2건 추가 · 총 1,533건"]
    pool -->|중복 68건 제거| screen["제목·초록 선별 1,465건"]
    screen -->|1,401건 제외| seek["원문 확보 시도 64건"]
    seek -->|미확보 2건| assess["원문 검토 62건"]
    assess -->|동일 자료원 1건 제외| included["최종 61편 · 4개 근거군"]
    included --> quality["6개 영역 품질평가<br/>근거군 비교와 민감도 분석"]
    included --> indicators["6개 측정 지표 범주<br/>공출현 분석"]
    quality --> map["경로별 근거와 연구 공백 정리"]
    indicators --> map
```

원격수술 네트워크·햅틱 19편, 로봇수술 작업부하 17편, 수술 VR/AR 실재감·플로 14편, 수술 디지털 트윈 11편을 분석했습니다. 코더 간 신뢰도는 별도 검증 표본의 **합의 전 판정**으로 계산했습니다. 선별 50건과 원문 18편은 최종 61편에 더해지는 문헌 수가 아닙니다.

### 2. 후속 실험에서 검증할 원격수술 HCI 모형

원고 그림 1과 가설 H1–H6을 요약했습니다. 화살표는 후속 연구에서 검증할 가설을 나타냅니다. 문헌의 측정 지표가 함께 나타나는 빈도만으로는 인과관계를 확인할 수 없습니다.

```mermaid
flowchart TD
    dt["디지털 트윈 설계 기능<br/>양방향 동기화 충실도 · 지연 보상 예측 표시<br/>가상 사전시험 · 환자 상태 증강"]
    dt --> x["다차원적 상호작용성<br/>감각적 · 의미적 · 행동적"]
    x -->|H1 · H1a–H1c| presence["텔레프레즌스"]
    presence -->|H2| flow["플로"]
    flow -->|H3 역U자| allocation["인지 자원 배분<br/>자원 동원 수준과 감시 여유"]
    allocation -->|H4 자원 동원과 수행의 역U자 관계| performance["객관적 과제 수행"]
    allocation -->|H4 감시 여유 증가| safety["안전 관련 사건 위험 감소"]
    x -->|H5 직접효과| performance
    flow -.->|과도한 몰입| warning["상황인식과 경고 탐지 저하 가능성"]
```

**H6의 순차 간접효과**는 상호작용성이 텔레프레즌스, 플로, 인지 자원 배분을 차례로 거쳐 객관적 수행에 미치는 효과입니다. H3과 H4의 비선형성을 고려해 몰입 수준에 따라 이 효과가 달라지는지 검토합니다.

## 폴더 구조도

최상위 폴더에 분석 장부와 실행 코드가 있습니다. 하위 폴더 3개에는 검색·선별 기록, 신뢰도 검증 자료, 통계 결과를 구분해 두었습니다.

```mermaid
flowchart TD
    root["심사용 재현자료 · 37개 파일"]
    root --> top["최상위 파일 · 16개"]
    root --> search["search/ · 4개"]
    root --> rel["reliability/ · 6개"]
    root --> stats["statistics/ · 11개"]
    top --> data["61편 장부와 분석 코드<br/>판정 근거와 변경 이력"]
    search --> flow["검색식 12개와 선별 1,465건<br/>선정 흐름과 판정 기록"]
    rel --> check["선별 50건과 원문 18편<br/>합의 기록과 표 8 재계산"]
    stats --> result["주 분석과 민감도 분석<br/>측정 지표 공출현 결과"]
```

**분석 결과를 확인하려면** [61편 장부](./dataset_61.csv)와 [분석 코드](./quant.py)를 먼저 보고, 재계산한 값을 [통계 결과](./statistics/quant.json)와 비교합니다. **표 8**은 [합의 전 판정 자료](./reliability/)와 [신뢰도 계산 코드](./reliability/reliability.py)를 사용해 별도로 재현합니다.

<details>
<summary>폴더별 전체 파일 목록 보기 (37개)</summary>

- **최상위 폴더** (16개)
  - [`.gitattributes`](./.gitattributes)
  - [`.gitignore`](./.gitignore)
  - [`LICENSE`](./LICENSE)
  - [`README.md`](./README.md)
  - [`SHA256SUMS.txt`](./SHA256SUMS.txt)
  - [`audit_31.csv`](./audit_31.csv)
  - [`change_log.csv`](./change_log.csv)
  - [`change_log_v3.10_fulltext.csv`](./change_log_v3.10_fulltext.csv)
  - [`change_log_v3.7_package.csv`](./change_log_v3.7_package.csv)
  - [`change_log_v3.9_S59.csv`](./change_log_v3.9_S59.csv)
  - [`dataset_61.csv`](./dataset_61.csv)
  - [`figures.py`](./figures.py)
  - [`historical_0930_table6.csv`](./historical_0930_table6.csv)
  - [`historical_45_evidence_crosswalk.csv`](./historical_45_evidence_crosswalk.csv)
  - [`prisma_expected61.json`](./prisma_expected61.json)
  - [`quant.py`](./quant.py)
- **`search/`** (4개)
  - [`decisions.csv`](./search/decisions.csv)
  - [`flow.csv`](./search/flow.csv)
  - [`queries.csv`](./search/queries.csv)
  - [`screening.csv`](./search/screening.csv)
- **`reliability/`** (6개)
  - [`consensus_49_cells.csv`](./reliability/consensus_49_cells.csv)
  - [`fulltext18_precensus_long.csv`](./reliability/fulltext18_precensus_long.csv)
  - [`post_consensus_adjustments_16papers_21cells.csv`](./reliability/post_consensus_adjustments_16papers_21cells.csv)
  - [`reliability.py`](./reliability/reliability.py)
  - [`screening50_precensus.csv`](./reliability/screening50_precensus.csv)
  - [`table8_reproduced.csv`](./reliability/table8_reproduced.csv)
- **`statistics/`** (11개)
  - [`design.csv`](./statistics/design.csv)
  - [`directness.csv`](./statistics/directness.csv)
  - [`domain_spearman.csv`](./statistics/domain_spearman.csv)
  - [`domains.csv`](./statistics/domains.csv)
  - [`flag_score.csv`](./statistics/flag_score.csv)
  - [`group_indicator.csv`](./statistics/group_indicator.csv)
  - [`groups.csv`](./statistics/groups.csv)
  - [`mw.csv`](./statistics/mw.csv)
  - [`pair.csv`](./statistics/pair.csv)
  - [`quant.json`](./statistics/quant.json)
  - [`sens.csv`](./statistics/sens.csv)

</details>

## 파일 구성

| 파일 | 내용 |
|---|---|
| `dataset_61.csv` | 근거군, 설계 유형, 수술 맥락 직접성, 품질평가 여섯 영역, 측정 지표 여섯 범주 및 판정 근거 |
| `search/` | 선별 흐름, 변경 문헌 판정, 검색 풀의 단계별 기록 및 3개 DB의 검색식 12개 |
| `audit_31.csv`, `change_log.csv` | 원문 재대조의 판정과 위치, 종전 장부 대비 정정값 |
| `historical_0930_table6.csv` | 9월 30일 투고본 표 6의 역사적 점수 45개. 현재 자료와 동일 문헌으로 연결되는 43편만 쌍대 비교에 사용 |
| `quant.py`, `statistics/` | 재분석 코드, JSON과 CSV 출력 |
| `figures.py`, `prisma_expected61.json` | 확정 장부와 선별 집계를 바탕으로 그림 2–6을 생성하는 코드와 입력 |
| `reliability/` | 합의 전 판정(선별 50건, 원문 18편)의 익명 입력, 합의 49셀, 사후 조정 16편 21셀 기록, 표 8 재계산 코드(`reliability.py`) |
| `change_log_v3.7_package.csv` | v3.5.17 패키지 대비 판정 근거 문구 정정 5건(점수·지표 변경 없음) |
| `change_log_v3.9_S59.csv` | S59 원문 대조에 따른 코딩 정정(설계·점수·지표) |
| `change_log_v3.10_fulltext.csv` | IEEE·ACM 문헌 원문 재대조에 따른 점수·지표 정정 |

행 식별자는 판본 간 비교를 위한 안정적 식별자이며 연속 번호가 아닙니다. `quality_grade`는 이전 데이터 구조와 호환하기 위한 필드로 현행 품질 분석에는 사용하지 않습니다. 합의 전 선별 50건과 원문 18편에서 산출한 신뢰도는 역사적 비교 표본의 통계이므로 이 61편 합의·정정 장부로 새로 산출하지 않습니다. 대신 `reliability/`의 합의 전 판정 입력으로 표 8을 재계산할 수 있습니다(`python reliability/reliability.py`).

## 실행

Python 3.12와 NumPy, pandas, SciPy가 필요합니다. 패키지 폴더에서 실행합니다.

```sh
python -m pip install numpy pandas scipy
python quant.py --input dataset_61.csv --old historical_0930_table6.csv --outdir reproduced --n-perm 100000 --seed 20261203
```

`reproduced/quant.json`의 입력 SHA-256과 통계값을 `statistics/quant.json`과 대조합니다. 코드는 입력 매체를 덮어쓰지 않습니다. 검증 환경: Python 3.12.10, NumPy 2.5.3, pandas 3.0.5, SciPy 1.18.1. 다른 버전에서는 Wilcoxon 등의 기본 근사 방식이 달라질 수 있습니다.

그림 2–6 재출력에는 Pillow와 한글 글꼴이 필요합니다. 기본값은 Windows의 맑은 고딕이며, 다른 운영체제에서는 `FIG_FONT`, `FIG_FONT_BOLD`(글꼴 파일 경로)와 `FIG_FONT_INDEX`(.ttc 묶음의 번호, Noto Sans CJK KR은 1)를 지정합니다. 원고의 그림 2–6은 Noto Sans CJK KR로 출력했습니다.

```sh
python -m pip install Pillow
python figures.py dataset_61.csv prisma_expected61.json reproduced_figures
```

## 결과 확인

- DB 1,531건과 별도 인접 연구 2건에서 중복 68건을 제거했습니다. 1,465건을 선별한 뒤 원문 확보 시도 64건 → 미확보 2건 → 원문 검토 62건 → 동일 자료원 1건 제외 → 최종 61편입니다. 제외한 Shafiei 등(PMID 38242909)은 이미 포함된 S24(Atheef & Powar)와 같은 PhysioNet 공개 데이터를 사용했습니다. 논문은 별개이나 같은 자료의 결과를 독립 근거 두 건으로 세지 않기 위해 별도로 포함하지 않았습니다.
- Vurgun과 Condino는 기존 검색에 포함되어 있던 레코드를 재판정해 편입했습니다. S14의 저널 전문은 확보되지 않아 원문 검토 단계에 들지 않았습니다. 그 초록과 동반 학회초록은 보조 근거이며 별도의 연구 결과로 합산하지 않았습니다.
- 주 분석의 근거군 차이는 Kruskal–Wallis H(3)=7.08, p=.069로 유의하지 않았습니다. 설계강도 제외(S1, p=.056)를 포함한 모든 민감도 분석(S1–S6)에서도 유의하지 않았습니다.
- 기술조건–생리지표와 기술조건–심리경험의 Fisher 정확검정은 각각 BH q=.007입니다(정확값 .00703, `pair.csv`의 `fisher_q_exact`; `fisher_q` 열의 .00705는 반올림한 p로 계산한 값). 난수 시드 20261203으로 10만 회 순열검정을 수행하면 두 쌍의 BH q는 각각 .00660, .00788입니다. 검정 방식은 구분하여 보고합니다.
- 원문 재판정은 역사적 합의 전 점수의 변경이나 전수 중복 코딩을 뜻하지 않습니다. 동일 문헌 43편의 개정 전후 총점 차이 역시 정보출처와 평가 기준이 동시에 달라진 비교이며, 원문 확인만의 인과효과로 해석하지 않습니다.

## Historical 45-report evidence crosswalk

The crosswalk links 43 historical entries to their full-text locators, current directness and six-domain scores, and records two journal full texts not retrieved (Dambrauskas, PMID 42473205; Scheibert, PMID 42442699). Both were not retrieved in full text and therefore never entered full-text assessment (64 sought, 2 not retrieved, 62 assessed). The later S45 (Hagmann) is not the historical S45 (Scheibert). This is an evidence-location crosswalk, not a recovered record of the original assessment, new duplicate coding, or a claim of full-text verification for all 45. The 61-report dataset, figures and statistical outputs are unchanged.


## 검증 범위와 자료 보호

- 검색식은 기존 검색 기록에서 옮겼습니다. search/screening.csv에는 1,465건의 식별자와 최종 상태를 수록했습니다. PubMed 836건은 원본의 최종 상태 열이 비어 있어 선별 판정 Exclude 및 사유 ScreenExcluded가 함께 있는 경우에만 ScreenExcluded로 옮겼습니다. 원본의 초록, URL, 개별 선별자의 작업 메모 및 원본 문서 속성은 배포하지 않습니다.
- 합의 전 두 판정 열은 일치도 산출을 위해 유지했습니다. 합의 전 원본 파일 및 원본 대조용 해시는 제외했습니다. SHA256SUMS.txt는 현재 배포 파일만 검증합니다.
- 심리경험 지표는 10편, 주관적 작업부하 지표는 30편입니다. S48·S51·S53의 보관 자료는 첫 쪽으로 제한되므로 해당 근거의 확인 범위에 유의하십시오.
- audit_31.csv는 재검토 당시 기록입니다. 이후 S59 및 IEEE·ACM 정정 사항은 change_log_v3.9_S59.csv와 change_log_v3.10_fulltext.csv에 있습니다. 최종 분석에는 dataset_61.csv를 사용합니다.
- 저장소 최상위에서 python reliability/reliability.py를 실행하면 reliability/table8_reproduced.csv가 다시 작성됩니다. 배포 파일의 해시는 실행 전에 확인하십시오.
