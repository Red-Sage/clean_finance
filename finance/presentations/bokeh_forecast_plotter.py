from bokeh.plotting import figure, show
from bokeh.models import ColumnDataSource, HoverTool
import pandas as pd
from .theme.theme_provider import ThemeProvider




def plot_historical(data, key='Close', p=None, theme_name="blue"):
    theme = ThemeProvider(theme_name)

    if p is None:
        p = figure(x_axis_type='datetime', width=900, height=400, title="Historical Data Plot")

    source = ColumnDataSource(data)
    
    renderer = p.scatter(
                                     x='Date',
                                     y=key,
                                     source=source,
                                     #line_width=1,
                                     color=theme.get_color('actual'),
                                     legend_label=key,
                                     marker='.',
                                     size=10,
                                     )
    hover = HoverTool(
                                renderers=[renderer],
                                tooltips=[
                                                ("Date", "@Date{%F}"),
                                                (f"{key}", f"@{key}"),
                                                ],
                                formatters={'@Date': 'datetime'},
                                #mode='vline',
                                )
    p.add_tools(hover)
    p.legend.location = "top_left"
    p.xaxis.axis_label = "Date"
    p.yaxis.axis_label = key
    return p

def plot_forecast(forecast, p=None, theme_name="blue"):
    theme = ThemeProvider(theme_name)

    if p is None:
        p = figure(x_axis_type='datetime', width=900, height=400, title="Forecast Plot")

    # Merge original data with forecast
    #input_data = forecaster.data
    #key = [item for item in input_data.columns.tolist() if item not in ['date']] [0] 
    #forecast = forecaster.forecast
    #df_plot = pd.merge(input_data, forecast[['date', 'predictions', 'lower_bound', 'upper_bound']], on='date', how='right')
    
    source = ColumnDataSource(forecast)

    # Forecast line
    forecast_renderer = p.line('date', 'predictions', source=source, line_width=2, color=theme.get_color('forecast'), legend_label='Forecast')
    forecast_hover = HoverTool(
                                                renderers=[forecast_renderer],
                                                tooltips=[
                                                                ("Date", "@date{%F}"),
                                                                ("Forecast", "@predictions"),
                                                                ("Lower", "@lower_bound"),
                                                                ("Upper", "@upper_bound"),
                                                                ],
                                                formatters={'@date': 'datetime'},
                                                #mode='vline',
                                                )
    # Confidence interval
    p.varea(
                  x='date',
                  y1='lower_bound',
                  y2='upper_bound', source=source,
                  fill_alpha=0.9,
                  fill_color=theme.get_color('uncertainty'),
                  legend_label='Confidence Interval',
                  level='underlay',
                  )
    p.add_tools(forecast_hover)
    p.legend.location = "top_left"
    p.xaxis.axis_label = "Date"
    p.yaxis.axis_label = "Value"
    return p