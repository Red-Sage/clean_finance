from prophet import Prophet
import pandas as pd

from .abstract_forecaster import AbstractForecaster
from ..entities import Forecast 

class ProfetForecaster(AbstractForecaster):
    def __init__(self, **kwargs):
        self.model = Prophet(**kwargs)
        self._data = None
        self._forecast = None
        self.prophet_forecast = None
        self.symbol = None

    def fit(self, data, add_holidays=True, symbol=None):
        
        if add_holidays:
            self.model.add_country_holidays(country_name='US')
            
        self.symbol = symbol    
        self._data = data
        temp_data = data.rename(columns={data.columns[0]: 'ds', data.columns[1]: 'y'}) # Prophet requires these column names
        self.model.fit(temp_data)

    def predict(self, periods):
        future = self.model.make_future_dataframe(periods=periods)
        prophet_forecast = self.model.predict(future)
        self.prophet_forecast = prophet_forecast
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
        forecast = Forecast.from_data(
                                                        date=self.prophet_forecast['ds'],
                                                        predictions=self.prophet_forecast['yhat'],
                                                        upper_bound=self.prophet_forecast['yhat_upper'],
                                                        lower_bound=self.prophet_forecast['yhat_lower'],
                                                        symbol=self.symbol,
                                                        model_name='Prophet',
                                                        generated_at=pd.Timestamp.now(),
                                                    )
        return forecast