from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class EconomicDominanceDomain(ConstraintDomain):
    """
    DOMAIN IX — ECONOMIC DOMINANCE

    Purpose:
    Final gate. Even if quantum is technically feasible,
    it must dominate economically to justify a strategic shift.
    """

    domain_id = "DOMAIN_IX_ECONOMIC_DOMINANCE"
    execution_order = 9

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        Total cost of ownership (TCO):
        - quantum_hardware_cost
        - quantum_access_cost
        - quantum_engineering_overhead
        - quantum_operational_overhead

        Classical baseline:
        - classical_total_cost
        - classical_engineering_overhead

        Risk & opportunity:
        - quantum_failure_probability (0–1)
        - opportunity_cost_of_failure

        Strategic thresholds (business_context):
        - required_cost_advantage_ratio (e.g., 1.2 means 20% better)
        - max_acceptable_failure_risk
        """

        constraints = input_data.constraints
        business = input_data.business_context

        # ---- Extract quantum cost components ----
        quantum_hardware = constraints.get("quantum_hardware_cost")
        quantum_access = constraints.get("quantum_access_cost")
        quantum_engineering = constraints.get("quantum_engineering_overhead")
        quantum_operational = constraints.get("quantum_operational_overhead")

        quantum_total_cost = (
            quantum_hardware +
            quantum_access +
            quantum_engineering +
            quantum_operational
        )

        # ---- Extract classical baseline ----
        classical_total_cost = constraints.get("classical_total_cost")
        classical_engineering = constraints.get("classical_engineering_overhead")

        classical_effective_cost = (
            classical_total_cost + classical_engineering
        )

        # ---- Risk & opportunity ----
        failure_probability = constraints.get("quantum_failure_probability")
        opportunity_cost = constraints.get("opportunity_cost_of_failure")

        # ---- Strategic thresholds ----
        required_advantage = business.get("required_cost_advantage_ratio")
        max_failure_risk = business.get("max_acceptable_failure_risk")

        # ---- Derived economic metrics ----
        if quantum_total_cost == 0:
            cost_ratio = float("inf")
        else:
            cost_ratio = classical_effective_cost / quantum_total_cost

        expected_failure_loss = failure_probability * opportunity_cost

        metrics_used = {
            "quantum_total_cost": quantum_total_cost,
            "classical_effective_cost": classical_effective_cost,
            "cost_advantage_ratio": cost_ratio,
            "required_cost_advantage_ratio": required_advantage,
            "quantum_failure_probability": failure_probability,
            "expected_failure_loss": expected_failure_loss,
            "max_acceptable_failure_risk": max_failure_risk
        }

        # ---- HARD ELIMINATION RULES ----

        # No economic dominance
        if cost_ratio < required_advantage:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Quantum solution does not provide sufficient economic "
                    "advantage over classical alternatives. Cost dominance "
                    "threshold is not met."
                ),
                eliminating_constraint="cost_advantage_ratio",
                minimal_change_to_flip=(
                    "Reduce quantum TCO or demonstrate stronger classical cost limits."
                ),
                metrics_used=metrics_used
            )

        # Risk premium too high
        if failure_probability > max_failure_risk:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Quantum failure probability exceeds acceptable risk "
                    "threshold. Risk premium outweighs economic benefit."
                ),
                eliminating_constraint="quantum_failure_probability",
                minimal_change_to_flip=(
                    "Reduce operational risk or add fault-tolerant guarantees."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Quantum solution demonstrates clear economic dominance "
                "over classical alternatives within acceptable risk bounds."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    

    