from abc import ABC, abstractmethod

from ..models.dataset import TestCase
from ..models.eval_result import Score
from ..models.trace import RunTrace


class BaseEvaluator(ABC):
    @abstractmethod
    def evaluate(self, case: TestCase, trace: RunTrace) -> Score:
        raise NotImplementedError
