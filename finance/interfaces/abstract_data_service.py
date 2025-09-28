from abc import ABC, abstractmethod
from .valid_columns import valid_columns

class AbstractDataService(ABC):

    @abstractmethod
    def _get_data(self, symbol, start_date, end_date):
        # This method must get data from the service and return it in a format compliant with the 
        # checks implemented int get_data()
        ...

    def get_data(self, symbol, start_date, end_date):
        
        data = self._get_data(symbol, start_date, end_date)

        AbstractDataService.validate_columns(data)

        return data   

    def get_current_price(self, symbol):
        # Get the most recent price
        ...     

    @classmethod
    def validate_columns(cls, columns):
        
        missing = []
        for col in valid_columns:
            if col not in columns:
              missing.append(col)

        if missing:
            raise ValueError(f"These columns were missing from data: {missing}")   

