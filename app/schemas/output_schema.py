from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any


# -------------------------
# META
# -------------------------
class MetaInfo(BaseModel):
    problem_id: str
    evaluation_timestamp: str
    engine_version: str


# -------------------------
# DOMAIN RESULT
# -------------------------
class DomainResult(BaseModel):
    domain_id: str

    verdict: str = Field(
        description="pass | research_only | hard_fail"
    )

    severity: str = Field(
        description="low | medium | high | critical"
    )

    primary_limiter: Optional[str] = None

    reversibility: str = Field(
        description="easy | moderate | hard | irreversible"
    )

    metrics: Dict[str, Any] = Field(
        description="Key metrics used for this domain"
    )

    explanation: str

    counterfactual: Optional[str] = Field(
        description="What change could flip this domain outcome"
    )


# -------------------------
# SYSTEM INSIGHTS
# -------------------------
class SystemInsights(BaseModel):
    main_bottleneck: Optional[str]
    summary: str


# -------------------------
# COST ANALYSIS
# -------------------------
class CostAnalysis(BaseModel):
    classical_cost: float
    quantum_cost: float
    verdict: str = Field(
        description="quantum_better | similar | classical_better"
    )


# -------------------------
# TIME ANALYSIS
# -------------------------
class TimeAnalysis(BaseModel):
    classical_time: float
    quantum_time: float
    verdict: str = Field(
        description="quantum_faster | similar | classical_faster"
    )


# -------------------------
# RISK ANALYSIS
# -------------------------
class RiskAnalysis(BaseModel):
    risk_level: str = Field(
        description="low | medium | high"
    )
    notes: str


# -------------------------
# TRACEABILITY
# -------------------------
class TraceInfo(BaseModel):
    blocking_domains: List[str]
    research_domains: List[str]


# -------------------------
# FINAL OUTPUT
# -------------------------
class GuardrailOutput(BaseModel):
    meta: MetaInfo

    final_verdict: str = Field(
        description="STRATEGIC_QUANTUM_SHIFT | RESEARCH_TRACK | NO_GO"
    )

    quantum_adoption_decision: str = Field(
        description="ADOPT_QUANTUM | EXPERIMENTAL_RESEARCH_ONLY | DO_NOT_ADOPT_QUANTUM"
    )

    confidence: str = Field(
        description="high | medium | low"
    )

    domains: List[DomainResult]

    system_insights: SystemInsights

    cost_analysis: CostAnalysis
    time_analysis: TimeAnalysis
    risk_analysis: RiskAnalysis

    trace: TraceInfo

    