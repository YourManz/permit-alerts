from abc import ABC, abstractmethod
from datetime import date


class PermitFetcher(ABC):
    city: str

    @abstractmethod
    def fetch(self, since: date) -> list[dict]:
        """Return normalized permit dicts issued on or after `since`."""
        ...
