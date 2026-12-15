"""훈련 구간의 연 단위 순차 검증과 MA 모형 평가."""
import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.stats.diagnostic import acorr_ljungbox


def fit_ma(history, lag, q):
    """차분은 모형 내부에서 수행해 예측을 원래 단위로 반환한다."""
    seasonal = (0, 1, 0, 12) if lag == 12 else (0, 0, 0, 0)
    model = ARIMA(history, order=(0, int(lag == 1), q), seasonal_order=seasonal)
    with warnings.catch_warnings(record=True) as messages:
        warnings.simplefilter('always')
        fitted = model.fit()
    if not fitted.mle_retvals['converged'] or not np.isfinite(fitted.params).all():
        raise ValueError('모형 미수렴')
    return fitted, ' | '.join(str(item.message) for item in messages)


def evaluate(actual, pred):
    if not actual.index.equals(pred.index) or len(actual) == 0:
        raise ValueError('평가 날짜 불일치')
    error = actual - pred
    if not np.isfinite(error).all():
        raise ValueError('평가값 누락')
    mse = (error ** 2).mean()
    return dict(MSE=mse, RMSE=np.sqrt(mse), MAE=error.abs().mean())


def select_ma(history):
    """1977년과 1978년을 차례로 예측한다. 1979년은 입력받지 않는다."""
    rows, fits = [], {}
    for lag in (1, 12):
        for q in (1, 2, 3):
            row = dict(lag=lag, q=q, notes='')
            try:
                errors = []
                for end in (36, 48, 60):
                    past = history.iloc[:end]
                    model, note = fit_ma(past, lag, q)
                    if note:
                        row['notes'] += f'{end}개월 {note} '
                    if end < 60:
                        future = history.iloc[end:end+12]
                        score = evaluate(future, model.forecast(12))
                        row[str(future.index[0].year)] = score['RMSE']
                        errors.append(score['MSE'])
                row.update(CV_RMSE=np.sqrt(np.mean(errors)), AIC=model.aic, BIC=model.bic)
                fits[lag, q] = model
            except (ValueError, np.linalg.LinAlgError) as exc:
                row['notes'] += str(exc)
            rows.append(row)
    if not fits:
        raise RuntimeError(f'모든 후보 적합 실패 {rows}')
    results = pd.DataFrame(rows).sort_values(['CV_RMSE','q']).reset_index(drop=True)
    key = tuple(results.loc[0, ['lag','q']].astype(int))
    return results, key, fits[key]


def diagnose(model, q):
    resid = model.resid.iloc[model.loglikelihood_burn:]
    return resid, acorr_ljungbox(resid, lags=[6,12], model_df=q, return_df=True)


def forecast_table(history, actual, model):
    pred = model.get_forecast(steps=12)
    base = history.iloc[-12:].copy()
    base.index = base.index + pd.DateOffset(years=1)
    table = pd.DataFrame({'actual':actual, 'MA':pred.predicted_mean, 'prior_year':base})
    metrics = pd.DataFrame({k:evaluate(actual, table[k]) for k in ['MA','prior_year']}).T
    table[['lower95','upper95']] = pred.conf_int().to_numpy()
    table['error'] = actual - table.MA
    return table, metrics
