from abc import ABC, abstractmethod
import pandas as pd



class AbstractForecastStore(ABC):
    @abstractmethod
    def save(self, forecast):
        pass

    @abstractmethod
    def load(self, symbol: str, model: str, date: str) -> "Forecast":
        pass

    @abstractmethod
    def list(self) -> list:
        pass

    @abstractmethod
    def find(self, symbol=None, model=None, date=None) -> "Forecast":
        pass
