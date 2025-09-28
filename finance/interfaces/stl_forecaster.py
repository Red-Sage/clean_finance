from statsmodels.tsa.seasonal import STL
import pandas as pd

from .abstract_forecaster import AbstractForecaster
from ..entities import Forecast

class STLForecaster(AbstractForecaster):
    def __init__(self, period=365, seasonal=7):
        self.period = period
        self.seasonal = seasonal
        self.model = None
        self._data = None
        self._forecast = None
        key = None

    def fit(self, data, key=None):

        key = [col for col in data.columns if col !='date']
        if len(key) != 1:
            raise ValueError("Data must contain exactly one value column besides 'date'.")
        key = key[0]

        self.model = STL(data[key], period=self.period, seasonal=self.seasonal)
        self._data = data
        self.key = key
        
    def predict(self, periods):
        result = self.model.fit()
        
        # Naive forecast: last observed value + seasonal component
        last_value = self._data.iloc[-1, 1]
        seasonal_component = result.seasonal[-self.period:]
        
        predictions = []
        for i in range(periods):
            seasonal_index = i % self.period
            prediction = last_value + seasonal_component[seasonal_index]
            predictions.append(prediction)
        
        # Create future dates
        last_date = self._data.iloc[-1, 0]
        future_dates = pd.date_range(start=last_date, periods=periods + 1, closed='right')
        
        # For simplicity, set upper and lower bounds as +/- 10% of predictions
        upper_bound = [pred * 1.1 for pred in predictions]
        lower_bound = [pred * 0.9 for pred in predictions]
        
        self._forecast = Forecast.from_data(
            date=future_dates,
            predictions=predictions,
            upper_bound=upper_bound,
            lower_bound=lower_bound
        )
        
        return self.forecast

    @property
    def predicted_values(self):
        return self._forecast['predictions']

    @property
    def upper_bound(self):
        return self._forecast['upper_bound']

    @property
    def lower_bound(self):
        return self._forecast['lower_bound']
    
    @property
    def data(self):
        return self._data
    
    @property
    def forecast(self):
        return self._forecast