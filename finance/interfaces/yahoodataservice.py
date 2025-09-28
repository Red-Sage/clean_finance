import yfinance as yf
#import yahooquery as yq
#yf.utils.multitasking.set_max_threads(1)


from .abstract_data_service import AbstractDataService


class YahooDataService(AbstractDataService):  
    def _get_data(self, symbol, start_date, end_date):
        
        data = yf.download([symbol], start=start_date, end=end_date, auto_adjust=False, threads=False)

        data.columns = data.columns.droplevel(1)
        data = data.reset_index()

        YahooDataService.validate_columns(data.columns)

        return data
    
    def get_current_price(self, symbol):
        stock = yf.Ticker(symbol)
        return stock.info['regularMarketPrice']

    
    #def get_holdings(self, symbol):

    #    fund = yq.Ticker(symbol)
    #    fund.fund_holding_info.keys()

    #    return fund
    
    
 
