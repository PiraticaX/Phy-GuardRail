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

router = APIRouter(
    tags=["Physics GuardRail"],
)


@router.post(
    "/evaluate",
    response_model=dict,
    summary="Evaluate quantum feasibility using Physics GuardRail",
    description="""
Evaluates whether **quantum computing should be adopted, rejected, or limited to research**
for a given problem using the **Physics GuardRail constraint-closure engine**.

---

### 🔹 What happens internally
The input is evaluated sequentially across **nine deterministic constraint domains**:

1. **Problem Ontology**
2. **Classical Computation Ceiling**
3. **Business Feasibility**
4. **Data & Information Geometry**
5. **Quantum Resource Requirements**
6. **Noise, Errors & Thermodynamics**
7. **Measurement & Statistics**
8. **Temporal Feasibility**
9. **Economic Dominance**

Each domain may:
- Pass
- Signal **Research Only**
- Trigger a **Hard Failure**

The engine then produces a **final, auditable verdict**.

---

### 🔹 Possible Final Verdicts
- **NO_GO** — Quantum is invalid under current constraints
- **RESEARCH_TRACK** — Valid only for experimental research
- **STRATEGIC_QUANTUM_SHIFT** — Quantum adoption is justified

---

### 🔐 Authentication
This endpoint is protected using an **API key**.
"""
)
def evaluate_guardrail(
    input_data: GuardrailInput,
    client=Depends(verify_api_key)
):
    """
    Deterministic + Observational Physics GuardRail Evaluation

    - Accepts constraint-rich JSON input
    - Applies strict sequential elimination
    - Produces a fully traceable decision object
    """

    # Initialize observation context (for traceability & future extensions)
    observation_context = ObservationContext()

    # Register all constraint domains in execution order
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

    # Run the constraint-closure engine
    engine = ConstraintClosureEngine(domains)
    result = engine.evaluate(input_data, observation_context)

    # Attach client metadata (useful for audit / QSaaS usage)
    result["client"] = client

    return result