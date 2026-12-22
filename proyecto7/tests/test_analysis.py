import unittest
from pathlib import Path

import pandas as pd

from analysis_utils import (
    by_type, filter_data, get_summary, load_data, missing_report,
    prepare_data, price_odometer_correlation, scatter_sample,
)

ROOT = Path(__file__).resolve().parents[1]


class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data(ROOT / "vehicles_us.csv")

    def test_source_and_summary(self):
        self.assertEqual(self.data.shape, (51525, 13))
        self.assertEqual(self.data.duplicated().sum(), 0)
        stats = get_summary(self.data)
        self.assertEqual(stats["price_median"], 9000)
        self.assertEqual(stats["odometer_median"], 113000)
        self.assertEqual(stats["days_median"], 33)

    def test_filters(self):
        result = filter_data(self.data, types=["SUV"], fuels=["gas"],
                             price_range=(5000, 15000))
        self.assertGreater(len(result), 0)
        self.assertTrue(result["type"].eq("SUV").all())
        self.assertTrue(result["fuel"].eq("gas").all())
        self.assertTrue(result["price"].between(5000, 15000).all())
        self.assertEqual(len(filter_data(self.data)), len(self.data))

    def test_segment_counts(self):
        stats = by_type(self.data).set_index("type")
        self.assertEqual(stats["listings"].sum(), len(self.data))
        self.assertEqual(stats.loc["SUV", "listings"], 12405)
        self.assertEqual(stats.loc["truck", "median_price"], 14995)

    def test_missing_values_are_not_imputed(self):
        report = missing_report(self.data).set_index("column")
        self.assertEqual(report.loc["odometer", "missing"], 7892)
        self.assertEqual(report.loc["price", "missing"], 0)
        self.assertEqual(report.loc["is_4wd", "missing"], 25953)

    def test_correlation_and_sample(self):
        correlation, pairs = price_odometer_correlation(self.data)
        self.assertEqual(pairs, 43633)
        self.assertAlmostEqual(correlation, -0.420299, places=5)
        sample = scatter_sample(self.data)
        self.assertEqual(len(sample), 4000)
        pd.testing.assert_frame_equal(sample, scatter_sample(self.data))

    def test_empty_result(self):
        empty = filter_data(self.data, types=["not-a-type"])
        self.assertTrue(empty.empty)
        self.assertTrue(pd.isna(get_summary(empty)["price_median"]))
        correlation, pairs = price_odometer_correlation(empty)
        self.assertEqual(pairs, 0)
        self.assertTrue(pd.isna(correlation))

    def test_invalid_numbers_and_missing_columns(self):
        raw = self.data.head(1).copy()
        raw.loc[raw.index[0], "price"] = 0
        raw.loc[raw.index[0], "odometer"] = -1
        clean = prepare_data(raw)
        self.assertTrue(clean["price"].isna().all())
        self.assertTrue(clean["odometer"].isna().all())
        with self.assertRaises(ValueError):
            prepare_data(raw.drop(columns=["price"]))


if __name__ == "__main__":
    unittest.main()
