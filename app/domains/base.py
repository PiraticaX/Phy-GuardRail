from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any

class DomainVerdict(Enum):
    PASS = "pass"
    HARD_FAIL = "hard_fail"
    RESEARCH_ONLY = "research_only"

@dataclass(frozen=True)
class DomainResult:
    domain_id: str
    verdict: DomainVerdict
    explanation: str
    eliminating_constraint: Optional[str]
    minimal_change_to_flip: Optional[str]
    metrics_used: Dict[str, Any]

class ConstraintDomain(ABC):
    domain_id: str
    execution_order: int

    @abstractmethod
    def evaluate(self, input_data, observation_context) -> DomainResult:
        pass

    