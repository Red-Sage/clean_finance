from abc import ABC, abstractmethod

class AbstractForecaster(ABC):

    @abstractmethod
    def fit(self, data):
        ...

    @abstractmethod
    def predict(self, periods):
        ...

    @property
    @abstractmethod
    def predicted_values(self):
        ...

    @property
    @abstractmethod
    def upper_bound(self):
        ...

    @property
    @abstractmethod
    def lower_bound(self):
        ...

    @property
    @abstractmethod
    def data(self):
        ...