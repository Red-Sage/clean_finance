import unittest
import pandas as pd
from context import finance

Forecast = finance.entities.forecast.Forecast

class DummyStore:
    def __init__(self):
        self.saved = None
        self.mock_df = pd.DataFrame({
            "date": pd.date_range("2023-01-01", periods=3),
            "predictions": [1.0, 2.0, 3.0],
            "upper_bound": [1.2, 2.2, 3.2],
            "lower_bound": [0.8, 1.8, 2.8],
        })

    def load(self, symbol, model, generated_at):
        return self.mock_df.copy()

    def save(self, forecast):
        self.saved = forecast.copy()


class TestForecast(unittest.TestCase):

    def test_from_data_valid(self):
        fc = Forecast.from_data(
            date=["2023-01-01", "2023-01-02"],
            predictions=[1.0, 2.0],
            upper_bound=[1.1, 2.1],
            lower_bound=[0.9, 1.9],
            symbol="SPY",
            model_name="Prophet",
            generated_at="2023-01-01"
        )
        self.assertIsInstance(fc, Forecast)
        self.assertEqual(fc.symbol, "SPY")
        self.assertIn("predictions", fc.columns)

    def test_validate_missing_column(self):
        df = pd.DataFrame({"date": ["2023-01-01"], "predictions": [1.0]})
        fc = Forecast(df)
        with self.assertRaises(ValueError) as context:
            fc.validate()
        self.assertIn("Missing required columns", str(context.exception))

    def test_load_from_store(self):
        store = DummyStore()
        fc = Forecast.load(store, symbol="SPY", model="Prophet", generated_at="2023-01-01")
        self.assertIsInstance(fc, Forecast)
        self.assertEqual(fc.symbol, "SPY")
        self.assertEqual(len(fc), 3)

    def test_save_to_store(self):
        store = DummyStore()
        fc = Forecast.from_data(
            date=["2023-01-01"],
            predictions=[1.0],
            upper_bound=[1.1],
            lower_bound=[0.9],
            symbol="SPY",
            model_name="Prophet",
            generated_at="2023-01-01"
        )
        fc.save(store)
        self.assertIsNotNone(store.saved)
        self.assertIsInstance(store.saved, Forecast)
        self.assertEqual(store.saved.symbol, "SPY")

 
if __name__ == "__main__":
    unittest.main()