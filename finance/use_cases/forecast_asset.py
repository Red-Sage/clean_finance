import pandas as pd
from bokeh.io import show

from ..presentations import bokeh_forecast_plotter

class ForecastAsset:
    def __init__(self, asset, forecaster):
        self.asset = asset
        self.forecaster = forecaster
        self.key = None

    def get_forecast(self, periods, key='Close'):
        self.key = key
        time_series = pd.DataFrame({
                                                            'date': self.asset['Date'],
                                                            f'{key}': self.asset[key],
                                                         })
        
        self.forecaster.fit(time_series, symbol=self.asset.symbol)
        forecast = self.forecaster.predict(periods=periods)
        return forecast
    
    def forecast_asset(self, periods, key='Close'):
        forecast = self.get_forecast(periods, key=key)
        
        p = bokeh_forecast_plotter.plot_historical(self.asset.data, key=key)
        bokeh_forecast_plotter.plot_forecast(forecast, p=p)

        show(p)

        return forecast

