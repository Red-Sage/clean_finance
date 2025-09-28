import pandas as pd

class Forecast(pd.DataFrame):
    _metadata = ["symbol", "model_name", "generated_at"]

    @property
    def _constructor(self):
        return Forecast

    def __init__(self, data, symbol=None, model_name=None, generated_at=None):
        super().__init__(data)
        self.symbol = symbol
        self.model_name = model_name
        self.generated_at = generated_at

    @classmethod
    def load(cls, store: "AbstractForecastStore", symbol: str, model: str, generated_at: str):
        df = store.load(symbol, model, generated_at)
        fc = cls(df, symbol=symbol, model_name=model, generated_at=generated_at)
        fc.validate()
        return fc
    
    @classmethod
    def from_data(cls, date, predictions, upper_bound, lower_bound, symbol=None, model_name=None, generated_at=None):
        df = pd.DataFrame({
            "date": pd.to_datetime(date),
            "predictions": predictions,
            "upper_bound": upper_bound,
            "lower_bound": lower_bound,
        })
        fc = cls(df, symbol=symbol, model_name=model_name, generated_at=generated_at)
        fc.validate()
        return fc

    def validate(self):
        required = {"date", "predictions", "upper_bound", "lower_bound"}
        missing = required - set(self.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        
    def save(self, store: "AbstractForecastStore"):
        store.save(self)
