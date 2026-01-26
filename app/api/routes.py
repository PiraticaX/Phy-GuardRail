from fastapi import APIRouter, Depends, HTTPException
from app.schemas.input_schema import GuardrailInput
from app.observation.observation_context import ObservationContext
from app.core.closure_engine import ConstraintClosureEngine
from app.auth.api_key import verify_api_key

from app.domains.domain_01_problem_ontology import ProblemOntologyDomain
from app.domains.domain_02_classical_ceiling import ClassicalComputationCeilingDomain
from app.domains.domain_03_business_feasibility import BusinessFeasibilityDomain
from app.domains.domain_04_data_geometry import DataInformationGeometryDomain
from app.domains.domain_05_quantum_resources import QuantumResourceRequirementsDomain
from app.domains.domain_06_noise_thermodynamics import NoiseErrorsThermodynamicsDomain
from app.domains.domain_07_measurement_statistics import MeasurementStatisticsDomain
from app.domains.domain_08_temporal_feasibility import TemporalFeasibilityDomain
from app.domains.domain_09_economic_dominance import EconomicDominanceDomain

router = APIRouter()


@router.post("/evaluate", response_model=dict)
def evaluate_guardrail(
    input_data: GuardrailInput,
    client=Depends(verify_api_key)
):
    """
    Deterministic Physics Guardrail API

    - Rejects invalid / incomplete JSON early
    - Never crashes on missing fields
    - Returns clear 400 errors for client mistakes
    """

    # --------------------------------------------------
    # 🔴 BASIC INPUT VALIDATION (FAIL FAST)
    # --------------------------------------------------

    if not input_data.constraints or not isinstance(input_data.constraints, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON: 'constraints' must be a non-empty object"
        )

    if not input_data.business_context or not isinstance(input_data.business_context, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON: 'business_context' must be a non-empty object"
        )

    # Minimal required fields to prevent Domain II crash
    required_constraints = [
        "classical_time_to_solution",
        "classical_cost_to_solution",
        "classical_energy_consumption"
    ]

    for field in required_constraints:
        if input_data.constraints.get(field) is None:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid JSON: missing required constraint '{field}'"
            )

    required_business_fields = [
        "max_acceptable_time",
        "max_acceptable_cost",
        "max_acceptable_energy"
    ]

    for field in required_business_fields:
        if input_data.business_context.get(field) is None:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid JSON: missing required business field '{field}'"
            )

    # --------------------------------------------------
    # ✅ SAFE TO EXECUTE GUARDRAIL
    # --------------------------------------------------

    observation_context = ObservationContext()

    domains = [
        ProblemOntologyDomain(),
        ClassicalComputationCeilingDomain(),
        BusinessFeasibilityDomain(),
        DataInformationGeometryDomain(),
        QuantumResourceRequirementsDomain(),
        NoiseErrorsThermodynamicsDomain(),
        MeasurementStatisticsDomain(),
        TemporalFeasibilityDomain(),
        EconomicDominanceDomain(),
    ]

    engine = ConstraintClosureEngine(domains)

    try:
        result = engine.evaluate(input_data, observation_context)
    except Exception as e:
        # Absolute last-resort safety net (should rarely trigger now)
        raise HTTPException(
            status_code=500,
            detail=f"Guardrail execution error: {str(e)}"
        )

    # Attach client metadata (internal use / QSaaS)
    result["client"] = client

    return result