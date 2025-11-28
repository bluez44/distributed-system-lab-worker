from abc import ABC, abstractmethod

class BasePlugin(ABC):
    @abstractmethod
    def initialize(self, config):
        pass

    @abstractmethod
    def run(self, data):
        pass

    @abstractmethod
    def finalize(self):
        pass