from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class ClassicalComputationCeilingDomain(ConstraintDomain):
    """
    DOMAIN II — CLASSICAL COMPUTATION CEILING

    Purpose:
    Eliminate quantum if best-known classical approaches already
    satisfy business constraints (time, cost, energy, maturity).
    """

    domain_id = "DOMAIN_II_CLASSICAL_COMPUTATION_CEILING"
    execution_order = 2

    def evaluate(self, input_data, observation_context):
        """
        Mandatory inputs expected in JSON (constraints section):

        - classical_exact_solver_available (bool)
        - classical_approximation_quality (float, 0–1)
        - classical_time_to_solution (seconds)
        - classical_cost_to_solution (currency units)
        - classical_energy_consumption (joules or relative scale)
        - classical_tooling_maturity (low | medium | high)
        - gpu_acceleration_effective (bool)
        - distributed_scaling_effective (bool)

        Business tolerances (business_context):

        - max_acceptable_time
        - max_acceptable_cost
        - max_acceptable_energy
        """

        constraints = input_data.constraints
        business = input_data.business_context

        # ---- Extract classical capability metrics (observational read) ----
        exact_solver = constraints.get("classical_exact_solver_available")
        approx_quality = constraints.get("classical_approximation_quality")
        time_to_solution = constraints.get("classical_time_to_solution")
        cost_to_solution = constraints.get("classical_cost_to_solution")
        energy_consumption = constraints.get("classical_energy_consumption")
        tooling_maturity = constraints.get("classical_tooling_maturity")

        gpu_effective = constraints.get("gpu_acceleration_effective")
        distributed_effective = constraints.get("distributed_scaling_effective")

        max_time = business.get("max_acceptable_time")
        max_cost = business.get("max_acceptable_cost")
        max_energy = business.get("max_acceptable_energy")

        metrics_used = {
            "exact_solver_available": exact_solver,
            "approximation_quality": approx_quality,
            "time_to_solution": time_to_solution,
            "cost_to_solution": cost_to_solution,
            "energy_consumption": energy_consumption,
            "tooling_maturity": tooling_maturity,
            "gpu_acceleration_effective": gpu_effective,
            "distributed_scaling_effective": distributed_effective,
            "business_max_time": max_time,
            "business_max_cost": max_cost,
            "business_max_energy": max_energy
        }

        # ---- Deterministic elimination logic ----

        classical_meets_time = time_to_solution <= max_time
        classical_meets_cost = cost_to_solution <= max_cost
        classical_meets_energy = energy_consumption <= max_energy

        classical_meets_business = (
            classical_meets_time and
            classical_meets_cost and
            classical_meets_energy
        )

        classical_is_strong = (
            exact_solver is True or
            approx_quality is not None and approx_quality >= 0.95
        )

        classical_is_mature = tooling_maturity in ["medium", "high"]

        acceleration_effective = gpu_effective or distributed_effective

        # ---- HARD ELIMINATION RULE ----
        if (
            classical_is_strong and
            classical_meets_business and
            classical_is_mature and
            acceleration_effective
        ):
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Best-known classical methods already satisfy all business "
                    "constraints (time, cost, energy) with mature tooling and "
                    "effective acceleration. Quantum provides no dominance "
                    "and is eliminated at the classical ceiling stage."
                ),
                eliminating_constraint="classical_dominance",
                minimal_change_to_flip=(
                    "Demonstrate classical time, cost, or energy exceeding "
                    "business tolerance at target scale."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS (quantum not eliminated here) ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Classical methods do not fully dominate under business "
                "constraints or lack sufficient maturity/acceleration. "
                "Quantum path is not eliminated at this stage."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    

    