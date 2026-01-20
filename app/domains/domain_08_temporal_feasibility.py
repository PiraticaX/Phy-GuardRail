from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class TemporalFeasibilityDomain(ConstraintDomain):
    """
    DOMAIN VIII — TEMPORAL FEASIBILITY

    Purpose:
    Downgrade quantum paths whose feasibility depends on
    speculative hardware or algorithmic breakthroughs.
    """

    domain_id = "DOMAIN_VIII_TEMPORAL_FEASIBILITY"
    execution_order = 8

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        Hardware trajectory:
        - required_qubit_scaling_factor
        - expected_noise_reduction_factor
        - connectivity_improvement_required (bool)

        Algorithmic maturity:
        - algorithm_maturity (proven | experimental | conjectural)
        - noise_stability (low | medium | high)

        Temporal context:
        - required_time_horizon_years
        - organization_planning_horizon_years
        """

        constraints = input_data.constraints

        # ---- Extract temporal feasibility metrics ----
        qubit_scaling = constraints.get("required_qubit_scaling_factor")
        noise_reduction = constraints.get("expected_noise_reduction_factor")
        connectivity_needed = constraints.get("connectivity_improvement_required")

        algorithm_maturity = constraints.get("algorithm_maturity")
        noise_stability = constraints.get("noise_stability")

        required_horizon = constraints.get("required_time_horizon_years")
        planning_horizon = constraints.get("organization_planning_horizon_years")

        metrics_used = {
            "required_qubit_scaling_factor": qubit_scaling,
            "expected_noise_reduction_factor": noise_reduction,
            "connectivity_improvement_required": connectivity_needed,
            "algorithm_maturity": algorithm_maturity,
            "noise_stability": noise_stability,
            "required_time_horizon_years": required_horizon,
            "organization_planning_horizon_years": planning_horizon
        }

        # ---- HARD FAILURE (Temporal impossibility) ----
        if required_horizon > planning_horizon * 2:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Quantum feasibility requires a time horizon far beyond "
                    "organizational planning limits. The solution cannot be "
                    "operationalized within any reasonable timeframe."
                ),
                eliminating_constraint="required_time_horizon_years",
                minimal_change_to_flip=(
                    "Reduce required hardware/algorithmic progress timeline."
                ),
                metrics_used=metrics_used
            )

        # ---- RESEARCH ONLY (Speculative dependency) ----
        if (
            algorithm_maturity in ["experimental", "conjectural"] or
            noise_stability == "low" or
            qubit_scaling > 10 or
            noise_reduction > 10 or
            connectivity_needed
        ):
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.RESEARCH_ONLY,
                explanation=(
                    "Quantum feasibility depends on speculative improvements "
                    "in hardware scaling, noise reduction, connectivity, or "
                    "algorithmic maturity. Suitable only for research tracking."
                ),
                eliminating_constraint="speculative_temporal_dependency",
                minimal_change_to_flip=(
                    "Demonstrate proven algorithms and near-term hardware readiness."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Quantum feasibility aligns with realistic hardware and "
                "algorithmic timelines."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    
    