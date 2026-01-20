from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class BusinessFeasibilityDomain(ConstraintDomain):
    """
    DOMAIN III — BUSINESS FEASIBILITY

    Purpose:
    Reject quantum solutions that violate business, safety,
    risk, or economic constraints even if technically feasible.
    """

    domain_id = "DOMAIN_III_BUSINESS_FEASIBILITY"
    execution_order = 3

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        - required_response_time (seconds)
        - quantum_expected_latency (seconds)
        - error_tolerance (float, e.g., 0.001)
        - quantum_expected_error (float)
        - safety_critical (bool)
        - financial_impact_of_error (currency units)

        Business context (business_context):

        - max_acceptable_latency
        - max_acceptable_error
        - max_acceptable_financial_risk
        - operational_risk_tolerance (low | medium | high)
        """

        constraints = input_data.constraints
        business = input_data.business_context

        # ---- Extract business-critical metrics ----
        required_response_time = constraints.get("required_response_time")
        quantum_latency = constraints.get("quantum_expected_latency")

        error_tolerance = constraints.get("error_tolerance")
        quantum_error = constraints.get("quantum_expected_error")

        safety_critical = constraints.get("safety_critical")
        financial_impact = constraints.get("financial_impact_of_error")

        max_latency = business.get("max_acceptable_latency")
        max_error = business.get("max_acceptable_error")
        max_financial_risk = business.get("max_acceptable_financial_risk")
        risk_tolerance = business.get("operational_risk_tolerance")

        metrics_used = {
            "required_response_time": required_response_time,
            "quantum_expected_latency": quantum_latency,
            "error_tolerance": error_tolerance,
            "quantum_expected_error": quantum_error,
            "safety_critical": safety_critical,
            "financial_impact_of_error": financial_impact,
            "max_acceptable_latency": max_latency,
            "max_acceptable_error": max_error,
            "max_acceptable_financial_risk": max_financial_risk,
            "operational_risk_tolerance": risk_tolerance
        }

        # ---- Deterministic business checks ----

        latency_violation = quantum_latency > max_latency
        error_violation = quantum_error > max_error
        financial_violation = financial_impact > max_financial_risk

        # Safety systems have zero tolerance for probabilistic failure
        if safety_critical and error_violation:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "The problem is safety-critical and the expected quantum "
                    "error rate exceeds allowable tolerance. Probabilistic "
                    "failure is unacceptable for this business context."
                ),
                eliminating_constraint="quantum_expected_error",
                minimal_change_to_flip=(
                    "Demonstrate deterministic or near-zero-error quantum execution."
                ),
                metrics_used=metrics_used
            )

        # Hard real-time violation
        if latency_violation:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Quantum execution latency exceeds the maximum acceptable "
                    "response time defined by business constraints."
                ),
                eliminating_constraint="quantum_expected_latency",
                minimal_change_to_flip=(
                    "Reduce quantum latency below business response-time threshold."
                ),
                metrics_used=metrics_used
            )

        # Financial risk override
        if financial_violation and risk_tolerance == "low":
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Financial impact of potential quantum error exceeds "
                    "business risk tolerance. Even rare failures are unacceptable."
                ),
                eliminating_constraint="financial_impact_of_error",
                minimal_change_to_flip=(
                    "Reduce financial exposure or increase fault tolerance."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Quantum execution does not violate time, accuracy, safety, "
                "or financial risk constraints defined by the business context."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    
    