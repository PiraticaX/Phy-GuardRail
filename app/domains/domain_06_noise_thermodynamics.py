from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class NoiseErrorsThermodynamicsDomain(ConstraintDomain):
    """
    DOMAIN VI — NOISE, ERRORS & THERMODYNAMICS

    Purpose:
    Eliminate quantum paths where noise sensitivity, error mitigation
    overhead, or thermodynamic maintenance costs dominate computation.
    """

    domain_id = "DOMAIN_VI_NOISE_ERRORS_THERMODYNAMICS"
    execution_order = 6

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        Noise & coherence:
        - error_amplification_rate
        - coherence_consumption_rate
        - entanglement_fragility (low | medium | high)

        Error mitigation:
        - measurement_amplification_factor
        - post_processing_overhead
        - bias_persistence (low | medium | high)

        Thermodynamics:
        - cooling_energy_per_run
        - qubit_reset_energy
        - entropy_production_rate

        Business / system context:
        - max_acceptable_maintenance_cost
        """

        constraints = input_data.constraints
        business = input_data.business_context

        # ---- Extract noise sensitivity metrics ----
        error_amp = constraints.get("error_amplification_rate")
        coherence_rate = constraints.get("coherence_consumption_rate")
        fragility = constraints.get("entanglement_fragility")

        # ---- Extract error mitigation metrics ----
        measurement_amp = constraints.get("measurement_amplification_factor")
        post_processing = constraints.get("post_processing_overhead")
        bias_persistence = constraints.get("bias_persistence")

        # ---- Extract thermodynamic metrics ----
        cooling_energy = constraints.get("cooling_energy_per_run")
        reset_energy = constraints.get("qubit_reset_energy")
        entropy_rate = constraints.get("entropy_production_rate")

        max_maintenance_cost = business.get("max_acceptable_maintenance_cost")

        # ---- Derived thermodynamic maintenance cost (deterministic) ----
        thermodynamic_cost = (
            cooling_energy +
            reset_energy +
            entropy_rate
        )

        metrics_used = {
            "error_amplification_rate": error_amp,
            "coherence_consumption_rate": coherence_rate,
            "entanglement_fragility": fragility,
            "measurement_amplification_factor": measurement_amp,
            "post_processing_overhead": post_processing,
            "bias_persistence": bias_persistence,
            "cooling_energy_per_run": cooling_energy,
            "qubit_reset_energy": reset_energy,
            "entropy_production_rate": entropy_rate,
            "derived_thermodynamic_cost": thermodynamic_cost,
            "max_acceptable_maintenance_cost": max_maintenance_cost
        }

        # ---- HARD ELIMINATION RULES ----

        # Physical maintenance dominates computation
        if thermodynamic_cost > max_maintenance_cost:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Thermodynamic maintenance cost (cooling, reset, entropy) "
                    "dominates the computation itself. The system expends more "
                    "resources maintaining quantum coherence than performing "
                    "useful computation."
                ),
                eliminating_constraint="derived_thermodynamic_cost",
                minimal_change_to_flip=(
                    "Reduce cooling, reset, or entropy production costs "
                    "below maintenance dominance threshold."
                ),
                metrics_used=metrics_used
            )

        # Error amplification instability
        if error_amp > 1.0 and fragility == "high":
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Error amplification combined with fragile entanglement "
                    "causes exponential degradation of computational fidelity."
                ),
                eliminating_constraint="error_amplification_rate",
                minimal_change_to_flip=(
                    "Reduce error amplification or stabilize entanglement."
                ),
                metrics_used=metrics_used
            )

        # Measurement overhead explosion
        if measurement_amp > 100 and post_processing > 1.0:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Excessive measurement amplification and post-processing "
                    "overhead nullify any computational advantage."
                ),
                eliminating_constraint="measurement_amplification_factor",
                minimal_change_to_flip=(
                    "Reduce measurement amplification or improve readout fidelity."
                ),
                metrics_used=metrics_used
            )

        # Persistent bias invalidates results
        if bias_persistence == "high":
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Persistent measurement bias cannot be mitigated through "
                    "post-processing and invalidates statistical correctness."
                ),
                eliminating_constraint="bias_persistence",
                minimal_change_to_flip=(
                    "Eliminate systematic bias or adopt bias-free readout."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Noise sensitivity, error mitigation overhead, and "
                "thermodynamic costs do not dominate computation."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    

    