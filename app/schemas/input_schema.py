from pydantic import BaseModel, Field
from typing import Dict, Any

class GuardrailInput(BaseModel):
    problem_id: str
    submission_timestamp: str

    constraints: Dict[str, Any] = Field(
        ...,
        description="All mandatory constraints across domains I–IX"
    )

    business_context: Dict[str, Any]
    hardware_context: Dict[str, Any]
    classical_context: Dict[str, Any]
    data_context: Dict[str, Any]

    