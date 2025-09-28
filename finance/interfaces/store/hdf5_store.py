import pandas as pd

from ...entities.forecast import Forecast
from .abstrac_store import AbstractForecastStore

class HDF5ForecastStore(AbstractForecastStore):
    def __init__(self, path="forecast_results.h5"):
        self.path = path

    def _build_key(self, symbol, model_name, generated_at):
        return f"/{symbol}/{model_name}/{generated_at}"

    def save(self, forecast: Forecast):
        symbol = getattr(forecast, "symbol", None)
        model_name = getattr(forecast, "model_name", None)
        generated_at = getattr(forecast, "generated_at", None)
        if not all([symbol, model_name, generated_at]):
            raise ValueError("Forecast must have symbol, model_name, and generated_at metadata.")
        
        key = self._build_key(symbol, model_name, generated_at)
        
        try:
            with pd.HDFStore(self.path) as store:
                store.put(key, forecast, format="table", data_columns=True)
        except Exception as e:
            with pd.HDFStore(self.path) as store:
                if key in store:
                    store.remove(key)
            raise IOError(f"Failed to save forecast: {e}")
        
    def _load_key(self, key):
        with pd.HDFStore(self.path) as store:
            df = store.get(key)
        return df
    
    def load(self, symbol, model_name, generated_at):

        closest_list = self.find(symbol, model_name, generated_at).values.flatten().tolist()
        key = self._build_key(*closest_list)
        return self._load_key(key)

    def list(self):
        with pd.HDFStore(self.path) as store:
            return [key for key in store.keys() if not key.endswith("metadata")]

    def find(self, symbol=None, model_name=None, generated_at=None):
        index = self._index()
        mask = pd.Series(True, index=index.index)
        if symbol:
            mask &= index["symbol"] == symbol
        if model_name:
            mask &= index["model_name"] == model_name
        if generated_at:
            mask &= index["generated_at"].str.startswith( generated_at)
        return index[mask]

    def _index(self):
        with pd.HDFStore(self.path) as store:
            entries = [
                key.strip("/").split("/")
                for key in store.keys()
                if not key.endswith("metadata")
            ]
        return pd.DataFrame(entries, columns=["symbol", "model_name", "generated_at"])
    
    def _get_latest_key(self, symbol, model_name):
        index = self._index()
        filtered = index[(index["symbol"] == symbol) & (index["model_name"] == model_name)]
        if filtered.empty:
            raise ValueError("No forecasts found for given symbol and model.")
        latest_row = filtered.sort_values("generated_at").iloc[-1]
        key = self._build_key(latest_row.symbol, latest_row.model_name, latest_row.generated_at)

        return key.strip("/").split("/")