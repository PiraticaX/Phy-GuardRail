from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class MeasurementStatisticsDomain(ConstraintDomain):
    """
    DOMAIN VII — MEASUREMENT & STATISTICS

    Purpose:
    Eliminate quantum paths where shot complexity, variance,
    or readout noise prevent statistically reliable convergence
    within the decision horizon.
    """

    domain_id = "DOMAIN_VII_MEASUREMENT_STATISTICS"
    execution_order = 7

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        Shot complexity:
        - required_confidence_level (0–1)
        - variance_reduction_rate
        - estimated_required_shots

        Readout characteristics:
        - readout_noise_level (low | medium | high)
        - readout_bias_drift (low | medium | high)

        Temporal/business context:
        - max_decision_time
        - time_per_shot
        """

        constraints = input_data.constraints
        business = input_data.business_context

        # ---- Extract statistical requirements ----
        confidence = constraints.get("required_confidence_level")
        variance_rate = constraints.get("variance_reduction_rate")
        required_shots = constraints.get("estimated_required_shots")

        readout_noise = constraints.get("readout_noise_level")
        bias_drift = constraints.get("readout_bias_drift")

        max_decision_time = business.get("max_decision_time")
        time_per_shot = constraints.get("time_per_shot")

        # ---- Derived convergence time ----
        total_measurement_time = required_shots * time_per_shot

        metrics_used = {
            "required_confidence_level": confidence,
            "variance_reduction_rate": variance_rate,
            "estimated_required_shots": required_shots,
            "readout_noise_level": readout_noise,
            "readout_bias_drift": bias_drift,
            "time_per_shot": time_per_shot,
            "total_measurement_time": total_measurement_time,
            "max_decision_time": max_decision_time
        }

        # ---- HARD ELIMINATION RULES ----

        # Convergence time exceeds decision horizon
        if total_measurement_time > max_decision_time:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Statistical convergence requires more measurement time "
                    "than the allowed decision horizon. Results cannot be "
                    "obtained in time to be actionable."
                ),
                eliminating_constraint="estimated_required_shots",
                minimal_change_to_flip=(
                    "Reduce required shots or increase decision time horizon."
                ),
                metrics_used=metrics_used
            )

        # Readout noise dominates variance reduction
        if readout_noise == "high" and variance_rate < 1.1:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "High readout noise combined with insufficient variance "
                    "reduction prevents reliable statistical convergence."
                ),
                eliminating_constraint="readout_noise_level",
                minimal_change_to_flip=(
                    "Improve readout fidelity or apply stronger error mitigation."
                ),
                metrics_used=metrics_used
            )

        # Bias drift invalidates confidence claims
        if bias_drift == "high" and confidence > 0.95:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "High readout bias drift undermines confidence guarantees "
                    "and invalidates statistical claims."
                ),
                eliminating_constraint="readout_bias_drift",
                minimal_change_to_flip=(
                    "Stabilize readout calibration or reduce confidence requirements."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Measurement statistics converge within acceptable time and "
                "confidence bounds."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    

    