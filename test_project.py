"""python -m unittest -v 로 독립 실행."""
import unittest
import tempfile
from preparation import SNAPSHOT, validate, parse_data, prepare
from analysis import by_year, seasonal_summary
from models import evaluate, select_ma, forecast_table
import numpy as np
import pandas as pd


class TestProject(unittest.TestCase):
    def setUp(self):
        self.df = parse_data(SNAPSHOT)

    def test_totals(self):
        self.assertEqual(self.df.sum().tolist(), [148077,107708,40369])

    def test_bad_values(self):
        for row in [[np.nan,1,1],[4,-1,5],[4,2.5,1.5],[9,3,4],[np.inf,1,1]]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                data = self.df.astype(float)
                data.iloc[0] = row
                validate(data)

    def test_dates(self):
        for data in [self.df.iloc[1:], self.df.iloc[::-1], self.df.iloc[[0]*72]]:
            with self.assertRaises(ValueError):
                validate(data)

    def test_changed_source(self):
        with self.assertRaises(ValueError):
            parse_data(SNAPSHOT.replace('1974,','1973,',1))

    def test_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            pd.testing.assert_frame_equal(self.df,prepare(folder))

    def test_zero_denominator(self):
        self.df.iloc[:12] = 0
        with self.assertRaises(ValueError):
            by_year(self.df)

    def test_shares(self):
        annual = by_year(self.df)
        np.testing.assert_allclose(annual.male_pct+annual.female_pct,100)

    def test_winter(self):
        winter = seasonal_summary(self.df.total)[1]
        self.assertEqual(winter.index.tolist(),list(range(1975,1980)))
        self.assertEqual(winter.loc[1976,'max'],3891)

    def test_metric(self):
        s = evaluate(pd.Series([3,7]),pd.Series([1,4]))
        self.assertAlmostEqual(s['RMSE'],np.sqrt(6.5))
        self.assertEqual(s['MSE'],6.5)

    def test_misaligned(self):
        with self.assertRaises(ValueError):
            evaluate(pd.Series([1]),pd.Series([1],index=[2]))

    def test_forecast(self):
        y = self.df.total.astype(float)
        train, test = y.iloc[:60], y.iloc[60:]
        scores, key, fit = select_ma(train)
        self.assertEqual(fit.nobs,60)
        self.assertLess(train.index.max(),test.index.min())
        result, metrics = forecast_table(train,test,fit)
        self.assertEqual(len(result),12)
        self.assertTrue((result.lower95 <= result.upper95).all())
        np.testing.assert_array_equal(result.prior_year,train.iloc[-12:])
        self.assertAlmostEqual(metrics.loc['MA','MSE'],sum(result.error**2)/12)
