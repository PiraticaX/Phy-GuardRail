from pydantic import BaseModel, Field
from typing import Dict, Any


class GuardrailInput(BaseModel):
    """
    Root input schema for the Physics GuardRail evaluation.

    This object contains all information required to determine
    whether quantum computing should be adopted, rejected,
    or restricted to research.
    """

    problem_id: str = Field(
        ...,
        description="Unique identifier for this problem or evaluation request"
    )

    submission_timestamp: str = Field(
        ...,
        description="ISO 8601 timestamp indicating when this request was submitted"
    )

    constraints: Dict[str, Any] = Field(
        ...,
        description=(
            "Constraint-rich object containing all mandatory metrics across "
            "constraint domains I–IX. This may include computational limits, "
            "data geometry properties, quantum resource requirements, noise "
            "characteristics, and economic factors."
        )
    )

    business_context: Dict[str, Any] = Field(
        ...,
        description=(
            "Business-level constraints such as cost limits, risk tolerance, "
            "latency requirements, and decision horizons."
        )
    )

    hardware_context: Dict[str, Any] = Field(
        ...,
        description=(
            "Quantum hardware capability limits, including supported qubit counts, "
            "circuit depth bounds, gate fidelity assumptions, and connectivity."
        )
    )

    classical_context: Dict[str, Any] = Field(
        ...,
        description=(
            "Optional contextual information about classical baselines, heuristics, "
            "or existing non-quantum solutions."
        )
    )

    data_context: Dict[str, Any] = Field(
        ...,
        description=(
            "Optional metadata about the data source, structure, or provenance "
            "used in the problem formulation."
        )
    )