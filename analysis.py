"""전체 기간의 기술통계와 훈련 구간의 정상성 검정."""
import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import acf, pacf, adfuller, kpss
from statsmodels.tools.sm_exceptions import InterpolationWarning
from statsmodels.tsa.seasonal import STL


def by_year(df):
    yearly = df.groupby(df.index.year).sum()
    yearly.index.name = 'year'
    if yearly.total.eq(0).any():
        raise ValueError('연간 합계가 0이므로 구성비 계산 불가')
    yearly['gap'] = yearly.male - yearly.female
    for col in df:
        yearly[col+'_yoy_pct'] = yearly[col].pct_change()*100
        if col != 'total':
            yearly[col+'_pct'] = yearly[col]/yearly.total*100
    return yearly


def seasonal_summary(y):
    month = y.groupby(y.index.month).agg(['mean','std','min','max'])
    month.index.name = 'month'
    month['daily_mean'] = (y/y.index.days_in_month).groupby(y.index.month).mean()
    cold = y[y.index.month.isin([12,1,2])]
    winters = cold.groupby(cold.index.year + (cold.index.month==12)).agg(
        ['size','idxmax','max','mean','std'])
    winters.index.name = 'winter_end'
    # 강건 분해는 전체 기간의 시각적 탐색에만 쓴다.
    fit = STL(y, period=12, robust=True).fit()
    parts = pd.DataFrame(dict(observed=y, trend=fit.trend, seasonal=fit.seasonal,
                              residual=fit.resid, rolling_sd=y.rolling(12).std()))
    return month, winters.loc[winters['size']==3], parts


def stationarity(history):
    versions = {'raw':history, 'd1':history.diff(), 'D12':history.diff(12),
                'd1+D12':history.diff(12).diff()}
    stats, corr = [], {}
    for name, series in versions.items():
        s = series.dropna()
        adf = adfuller(s, regression='c', autolag='AIC')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', InterpolationWarning)
            kp = kpss(s, regression='c', nlags='auto')
        stats.append([name,len(s),s.std(),adf[0],adf[1],adf[2],kp[0],kp[1],kp[2]])
        corr[name+'_acf'] = acf(s, nlags=18, fft=False)[1:]
        corr[name+'_pacf'] = pacf(s, nlags=18, method='ywm')[1:]
    tests = pd.DataFrame(stats, columns=['series','n','sd','ADF','ADF_p','ADF_lag',
                                         'KPSS','KPSS_p','KPSS_lag']).set_index('series')
    return versions, tests, pd.DataFrame(corr,index=pd.RangeIndex(1,19,name='lag'))
