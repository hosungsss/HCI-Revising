# 원격수술과 디지털 트윈의 HCI 근거지도 · 심사용 재현자료

원고 v3.11과 분석자료 v3.10은 같은 수치를 사용합니다. 아래 자료는 문헌 단위 분석용입니다. 후속 실험의 가설과 실험 결과를 구분해 주십시오.

이 패키지는 최종 본문 분석에 사용한 **61편의 문헌 단위 코딩 자료**를 담습니다. 앞서 검토한 60편 장부나 최초 제출본의 45편 자료와는 별도 판본입니다. 이곳의 자료는 문헌 코딩이며 새로운 참가자 자료나 실험 결과가 아닙니다.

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
