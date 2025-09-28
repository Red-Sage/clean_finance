import os
import pandas as pd
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
import scipy 
import sympy
import numpy as np
import sys

class Asset:
    def __init__(self, data_service, symbol, start_date='2005-1-1', end_date='today', period=12, rfrr=0.045):
        self.date_format = "%Y-%m-%d"
        if end_date.lower() == 'today':
            end_date = datetime.today()
            
        self._start_date = start_date
        self._end_date = end_date    
        self._data_service = data_service
        self.required_columns = 'date'
        self._symbol = symbol
        self._fit = None
        self.rfrr = rfrr #risk free rate of return
        self._sortino_ratio = None
        self._annual_returns = None
        self.I_mean_return = None
        self._avg_annual_return = None
        self._sharpe_ratio = None

        self._period = period # period in months

        self.load_data()

    def load_data(self):
        self.data = self._data_service.get_data(self._symbol, self._start_date, self._end_date)
        self._start_date = self.data.loc[0, 'Date']
        self._end_date = self.data.loc[:, 'Date'].iloc[-1]

    def __getitem__(self, key):
        return self.data[key]
    
    @property
    def end_date(self):
        return self._end_date
    
    @property
    def start_date(self):
        return self._start_date
    
    @start_date.setter
    def start_date(self, date):
        
        try:
            self._start_date = datetime.strptime(date, self.date_format)
            self._start_date = date
            self.load_data()
        except:
            raise RuntimeWarning(f"The date {date} could not be set because it does not match the format {self.date_format}")
        
    @property
    def symbol(self):
        return self._symbol
    
    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, data):
        
        if not isinstance(data, pd.DataFrame):
            try:
                data = pd.DataFrame(data)
            except ValueError:
                raise ValueError('Asset data must be array like.')
        
        self._data_service.validate_columns(data.columns)

        self._data = data 

    @property
    def period(self):
        return self._period

    @period.setter
    def period(self, period):
        self._period = period
        self.update_sortino_ratio()
    
    def bootstrap_annual_returns(self, num_samples=5000):
        periods = []
        delta_t = relativedelta(months=self.period)
        padded_start_date = self.start_date+delta_t

        # Bootstrap stats by drawing random end dates and calculating return
        temp_df = self.data[self.data['Date'] >= padded_start_date]
        rand_ends_idx = scipy.stats.randint.rvs(0, temp_df.shape[0]-1, size=num_samples)
        
        for idx  in rand_ends_idx:
            st = temp_df.loc[:, 'Date'].iloc[idx]
            en = st-delta_t
            periods.append([en, st])

        #while period_start + delta_t < self.end_date:
        #    periods.append([period_start, period_start + delta_t])
        #    period_start += relativedelta(months=1)

        annual_returns = []
        
        for period in periods:
            start_value = self.data[self.data['Date'] >= period[0]].loc[:, 'Adj Close'].iloc[0]
            end_value = self.data[self.data['Date'] >= period[1]].loc[:, 'Adj Close'].iloc[0]

            annual_returns.append(((end_value-start_value)/start_value)*(12/self._period))

        self._annual_returns = np.array(annual_returns)
        self._avg_annual_return = np.mean(self._annual_returns)

    def update_sortino_ratio(self, seed_loc=0.2, seed_scale=0.4, num_samples=5000):

        if self._annual_returns is None:
            self.bootstrap_annual_returns(num_samples=num_samples)
        
        self._fit = scipy.stats.weibull_min.fit(self.annual_returns, loc=seed_loc, scale=seed_scale) # fit is shape, location, scale 
        
        if self._fit[2] <= sys.float_info.epsilon:
            raise RuntimeWarning(f"Faild to fit {self._symbol}")

        shape, loc, scale, y, x = sympy.symbols('shape loc scale y x')
        y = (x-loc)/scale

        weib = (shape*y**(shape-1)*sympy.exp(-y**shape))/scale 
        
        # downside deviation or downside risk
        #DR = (sympy.integrate((self.rfrr-x)**2*weib.subs({shape:self._fit[0], loc:self._fit[1], scale:self._fit[2]}), (x, self._fit[1], self.rfrr)).evalf())**(1/2)
        
        ds_ret = self.annual_returns[self.annual_returns < self.rfrr]
        DR = np.sqrt(sum((self.rfrr-ds_ret)**2)/ds_ret.size)


        #self._mean_return = self._fit[1] + self._fit[2] * ((self._fit[0] - 1) / self._fit[0] )**(1 / self._fit[0] ) if self._fit[0]  > 1 else self._fit[1]
        self._mean_return = np.mean(self.annual_returns)
        self._sortino_ratio = (self._mean_return-self.rfrr)/DR
   
    def update_sharpe_ratio(self, num_samples=5000):

        stdev_of_returns = np.std(self.annual_returns)

        sharpe_ratio = (self._avg_annual_return - self.rfrr) / stdev_of_returns

        self._sharpe_ratio = sharpe_ratio

    @property
    def sharpe_ratio(self):
        if self._sharpe_ratio is None:
            self.update_sharpe_ratio()

        return self._sharpe_ratio


    @property
    def avg_annual_return(self):
        if self._avg_annual_return is None:
            self.bootstrap_annual_returns()
        
        return self._avg_annual_return

    @property
    def sortino_ratio(self):
        if self._sortino_ratio is None:
            self.update_sortino_ratio()

        return self._sortino_ratio
    
    @property
    def fit(self):
        if self._fit is None:
            self.update_sortino_ratio()

        return self._fit
    
    @property
    def annual_returns(self):
        if self._annual_returns is None:
            self.bootstrap_annual_returns()

        return self._annual_returns

    
          
          
      



