from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class DataInformationGeometryDomain(ConstraintDomain):
    """
    DOMAIN IV — DATA & INFORMATION GEOMETRY

    Purpose:
    Eliminate quantum (especially QML) when data encoding cost,
    structure, or noise dominates any potential quantum compute benefit.
    """

    domain_id = "DOMAIN_IV_DATA_INFORMATION_GEOMETRY"
    execution_order = 4

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        - feature_count (int)
        - correlation_rank (int)
        - sparsity_ratio (float, 0–1)
        - data_noise_level (low | medium | high)

        Encoding-related constraints:

        - encoding_method (angle | amplitude | basis | hybrid)
        - required_precision_bits (int)
        - encoding_circuit_depth (int)
        - reencoding_frequency (per_iteration | per_epoch | once)

        Pre-derived or observable estimates:

        - estimated_encoding_cost (relative units or time)
        - estimated_quantum_compute_cost (relative units or time)
        """

        constraints = input_data.constraints

        # ---- Extract data structure metrics ----
        feature_count = constraints.get("feature_count")
        correlation_rank = constraints.get("correlation_rank")
        sparsity_ratio = constraints.get("sparsity_ratio")
        data_noise = constraints.get("data_noise_level")

        # ---- Extract encoding metrics ----
        encoding_method = constraints.get("encoding_method")
        precision_bits = constraints.get("required_precision_bits")
        encoding_depth = constraints.get("encoding_circuit_depth")
        reencoding_frequency = constraints.get("reencoding_frequency")

        encoding_cost = constraints.get("estimated_encoding_cost")
        quantum_compute_cost = constraints.get("estimated_quantum_compute_cost")

        # ---- Derived metric: Encoding Dominance Factor (EDF) ----
        if quantum_compute_cost == 0:
            edf = float("inf")
        else:
            edf = encoding_cost / quantum_compute_cost

        metrics_used = {
            "feature_count": feature_count,
            "correlation_rank": correlation_rank,
            "sparsity_ratio": sparsity_ratio,
            "data_noise_level": data_noise,
            "encoding_method": encoding_method,
            "required_precision_bits": precision_bits,
            "encoding_circuit_depth": encoding_depth,
            "reencoding_frequency": reencoding_frequency,
            "estimated_encoding_cost": encoding_cost,
            "estimated_quantum_compute_cost": quantum_compute_cost,
            "encoding_dominance_factor": edf
        }

        # ---- HARD ELIMINATION RULE (PRIMARY QML KILL SWITCH) ----
        if edf > 1.0:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "The cost of encoding classical data into quantum states "
                    "dominates the quantum computation itself (EDF > 1). "
                    "Any potential quantum advantage is nullified by data "
                    "preparation overhead."
                ),
                eliminating_constraint="encoding_dominance_factor",
                minimal_change_to_flip=(
                    "Reduce encoding cost or increase quantum compute dominance "
                    "such that EDF ≤ 1."
                ),
                metrics_used=metrics_used
            )

        # ---- Secondary eliminators ----

        # High noise + high precision is unstable
        if data_noise == "high" and precision_bits > 12:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "High intrinsic data noise combined with high-precision "
                    "quantum encoding leads to unstable state preparation "
                    "and error amplification."
                ),
                eliminating_constraint="data_noise_level",
                minimal_change_to_flip=(
                    "Reduce required precision or pre-denoise data classically."
                ),
                metrics_used=metrics_used
            )

        # Frequent re-encoding destroys any speedup
        if reencoding_frequency == "per_iteration" and encoding_depth > 10:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Frequent data re-encoding with deep circuits introduces "
                    "prohibitive overhead, eliminating any net quantum benefit."
                ),
                eliminating_constraint="reencoding_frequency",
                minimal_change_to_flip=(
                    "Reduce re-encoding frequency or simplify encoding circuits."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Data structure and encoding costs do not dominate quantum "
                "computation. Quantum path is not eliminated at the data "
                "geometry stage."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    
    