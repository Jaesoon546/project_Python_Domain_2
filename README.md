# 영국 월별 호흡기 질환 사망자 예측 | 4차 팀프로젝트
직업훈련 2조 · Python 시계열 분석 · 1974년 1월부터 1979년 12월까지

[Colab에서 실행](https://colab.research.google.com/github/Jaesoon546/project_Python_Domain_2/blob/main/UK_Lung_Deaths_Review.ipynb) · [실행 결과 보기](executed.ipynb) · [월별 CSV](results/uk_lung_deaths.csv) · [분석 보고서 다운로드](https://raw.githubusercontent.com/Jaesoon546/project_Python_Domain_2/main/UK_Lung_Deaths_Report.html)

## 분석 결과
영국의 기관지염·폐기종·천식 사망자 148,077명 중 남성은 107,708명(72.74%), 여성은 40,369명이었다. 전체 사망자 수는 1974년 26,140명에서 1979년 22,938명으로 12.25% 감소했다.

![월별 사망자 수 히트맵](results/02_calendar.png)

월별 평균 합계는 1월(2,959.3명), 월별 일수를 보정한 하루 평균은 2월(102.6명)이 가장 높았다. 1976년 2월의 3,891명이 전체 기간 최고치였다. 이 자료만으로 증가 원인을 특정하기는 어렵다.

### 1979년 월별 사망자 예측

|모형|MSE (명²)|RMSE (명)|MAE (명)|
|---|---:|---:|---:|
|전년 동월|70,715.58|265.92|199.25|
|계절 차분 후 MA(3)|63,426.51|251.85|188.49|

![1979년 예측과 월별 오차](results/09_forecast.png)

RMSE는 5.29% 낮아졌다. 4월부터 두 모형의 예측은 같았고, 12월에는 두 모형 모두 576명을 과대 예측했다. [잔차 검정](results/10_ljung_box.csv)에서 12시차까지의 자기상관이 남았다(p=0.014). 한 해의 결과로 장기 성능을 판단하기 어렵다.

[검증 구간별 후보 비교](results/08_candidates.csv) · [월별 예측표](results/12_forecast.csv) · [전체 산출물](results/) · [테스트 기록](tests.log)

## 사용 방법
- 보고서만 읽기 — UK_Lung_Deaths_Report.html을 브라우저로 연다. 그림이 내장되어 있다.
- Google Colab — UK_Lung_Deaths_Review.ipynb 하나만 업로드하고 런타임 → 모두 실행. 왼쪽 파일 탭에서 UK_results.zip 저장. 실행 결과를 바로 보려면 executed.ipynb를 연다.
- 로컬 재현 — Python 3.12 가상환경에서 저장소를 내려받고 이 폴더에서 다음 명령을 실행한다. 실행 전 기존 결과를 보존하려면 별도 폴더에 복사한다.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python run.py
```

run.py는 신뢰하는 동봉 노트북만 IPython에서 실행하고 executed.ipynb, results/, UK_results.zip을 갱신한다. 보고서는 제공 시점의 고정 해석이다. 독립 실행을 위해 각 모듈과 같은 함수를 노트북에 넣었다. .py 파일만 바꿔도 노트북에 자동 반영되지는 않는다. 변경 시 양쪽을 맞춘다. Colab 기본 버전이 다르면 results/environment.txt와 대조한다. 버전 차이가 크면 로컬 환경을 우선한다.

## 코드와 산출물
| 담당·과제 | 코드 | 검토할 파일 |
|---|---|---|
|1 · 1,2,8,9|preparation.py|UKLungDeaths.R, uk_lung_deaths.csv, 01_audit.csv|
|2 · 3|analysis.py by_year|02_annual.csv와 그림 01|
|3 · 4|analysis.py seasonal_summary|03~05 CSV와 그림 02~04|
|4 · 5|analysis.py stationarity|06_stationarity.csv와 그림 05|
|5 · 6|analysis.py, models.py select_ma|07~09 CSV와 그림 06~07|
|6 · 10~12|models.py diagnose, forecast_table|10~13 CSV와 그림 08~09|
|공통 · 7|figures.py, output.py|PNG 9개, UTF-8 BOM CSV, 환경 정보|
|총괄|test_project.py|tests.log, results/tests.txt|

## 자료 정의와 검증
[R datasets 설명](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UKLungDeaths.html) · [R 원문](https://raw.githubusercontent.com/wch/r-source/trunk/src/library/datasets/data/UKLungDeaths.R)
1974.01~1979.12, 72개월, 단위 명. 월초 date는 해당 월을 나타낸다. total(ldeaths) = male(mdeaths) + female(fdeaths). 세 질환 합계다. 개별 질환, 인구 대비 위험이나 인과관계는 추정하지 않는다. 최초 연도 증감률, 첫 11개월 이동표준편차는 정의되지 않는다. 원본 결측과 구분한다.

공개 집계치만 사용한다. 인증정보, 개인 식별자, Drive 마운트가 필요 없다. 네트워크 사용은 기본 꺼짐이다. online=True로 설정하면 고정 HTTPS 주소에서 원문을 받아 SHA-256을 내장 원문과 대조한다. 연결 오류 시 내장 자료를 사용하고 원문이 달라지면 중단한다. R 명령은 실행하지 않는다. 월 누락·중복, 결측·음수·소수·합계 오류 시 원문을 대조하고 임의 보간하지 않는다. 쓰기 실패 시 결과 폴더 권한·용량을 확인한다.

## 평가 설계
1977년과 1978년 각 12개월을 예측하는 확장 창에서 MA 후보 6개를 비교했다. 각 시점 이전의 36개월과 48개월만 학습한다. 통합 검증 RMSE 최소, 동률이면 작은 q 순이다. 미수렴 후보는 notes와 함께 제외한다. 최종 60개월 적합 후 1979년 12개월을 한 번에 예측한다. 기준은 1978년 같은 달이며 음의 오차는 과대 예측이다. 잔차의 자기상관과 평가 연도가 한 해뿐이라는 한계를 보고한다. 기존 예제에서 1979년을 열람했으므로 독립적인 외부 검증이 아니다.

## 채점 기준 대조
기능 20점은 위 과제 매핑, 모듈화 15점은 입력·분석·모델·시각화 분리, 가독성 10점은 함수명·설명·단위, 알고리즘 15점은 날짜 인덱스 집계와 순차 검증으로 확인한다. 오류 처리 10점은 입력·수렴·예측 날짜 검증, 테스트 10점은 독립 테스트 11개, 문서화 10점은 README와 해석, 재현성 5점은 의존성과 원문 고정, 보안 5점은 공개 집계자료와 원문 비실행 원칙을 근거로 한다. 배점은 평가 기준이며 획득 점수가 아니다.
