import time

import ipywidgets as widgets
from IPython.display import display
from bokeh.io import show, output_notebook
from bokeh.plotting import figure
from jupyter_bokeh.widgets import BokehModel

from ..entities.forecast import Forecast
from . import bokeh_forecast_plotter



def forecast_selector(store):
    updating = False
    index = store.find()

    latest_data = index.sort_values(by='generated_at').iloc[-1].to_list()
    forecast = store.load(*latest_data)
    
    p = bokeh_forecast_plotter.plot_forecast(forecast)

    symbol_dropdown = widgets.Dropdown(description="Symbol:")
    model_dropdown = widgets.Dropdown(description="Model:")
    date_dropdown = widgets.Dropdown(description="Date:")
    output = widgets.Output()

    def update_models(change=None):
        nonlocal updating
        if updating:
            return
        
        try:
            updating = True
            symbol = symbol_dropdown.value
            models = sorted(store.find(symbol=symbol)["model_name"].unique())
            model_dropdown.options = models
            model_dropdown.value = models[0] if models else None
        finally:
            updating = False

        update_dates()

    def update_dates(change=None):
        nonlocal updating
        if updating:
            return
        
        try:
            updating = True
            symbol = symbol_dropdown.value
            model = model_dropdown.value
            dates = sorted(store.find(symbol=symbol, model_name=model)["generated_at"].unique())
            date_dropdown.options = dates
            date_dropdown.value = dates[0] if dates else None

        finally:
            updating = False

        on_selection(None)

        

    def on_selection(change):
        nonlocal updating
        if updating:
            return
        
        try:
            updating = True
            output.clear_output()
            symbol = symbol_dropdown.value
            model = model_dropdown.value
            date = date_dropdown.value
            with output:
                print(f"Selected: {symbol}, {model}, {date}")
                try:
                    forecast = Forecast.load(store, symbol=symbol, model=model, generated_at=date)
                    p.renderers = []
                    bokeh_forecast_plotter.plot_forecast(forecast, p=p)
                except Exception as e:
                    print(f"Error loading forecast: {e}")
        finally:
            time.sleep(0.1)
            updating = False



    # Initial population
    symbols = sorted(index["symbol"].unique())
    symbol_dropdown.options = symbols
    symbol_dropdown.value = symbols[0] if symbols else None
    update_models()

    # Observers
    symbol_dropdown.observe(update_models, names="value")
    model_dropdown.observe(update_dates, names="value")
    date_dropdown.observe(on_selection, names="value")

    display(symbol_dropdown, model_dropdown, date_dropdown, output, BokehModel(p))
    