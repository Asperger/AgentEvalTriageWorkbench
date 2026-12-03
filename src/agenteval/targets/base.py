from abc import ABC, abstractmethod

from ..models.dataset import TestCase
from ..models.trace import RunTrace


class BaseTarget(ABC):
    """System-under-test interface."""

    @abstractmethod
    def run(self, case: TestCase, run_id: str) -> RunTrace:
        """Execute one test case and return a structured trace."""
