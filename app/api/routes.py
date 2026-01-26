from fastapi import APIRouter, Depends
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
    result = engine.evaluate(input_data, observation_context)

    # Attach client metadata
    result["client"] = client

    return result

