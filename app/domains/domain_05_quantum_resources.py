from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict


class QuantumResourceRequirementsDomain(ConstraintDomain):
    """
    DOMAIN V — QUANTUM RESOURCE REQUIREMENTS

    Purpose:
    Eliminate quantum paths whose logical qubit, circuit depth,
    or entanglement requirements exceed realistic NISQ capabilities.
    """

    domain_id = "DOMAIN_V_QUANTUM_RESOURCE_REQUIREMENTS"
    execution_order = 5

    def evaluate(self, input_data, observation_context):
        """
        Mandatory constraints expected in JSON (constraints section):

        Logical qubits:
        - logical_qubit_count
        - ancilla_qubit_count
        - control_qubit_count
        - precision_bits

        Circuit depth:
        - circuit_layer_count
        - two_qubit_gate_ratio (0–1)
        - adaptive_circuit (bool)

        Entanglement geometry:
        - required_connectivity (all_to_all | nearest_neighbor | sparse)
        - non_local_interactions (bool)
        - entanglement_reuse_possible (bool)

        Hardware context (hardware_context):

        - max_logical_qubits_supported
        - max_circuit_depth_supported
        - max_two_qubit_gate_ratio
        - supported_connectivity
        """

        constraints = input_data.constraints
        hardware = input_data.hardware_context

        # ---- Extract logical qubit requirements ----
        logical_qubits = constraints.get("logical_qubit_count")
        ancilla_qubits = constraints.get("ancilla_qubit_count")
        control_qubits = constraints.get("control_qubit_count")
        precision_bits = constraints.get("precision_bits")

        total_logical_qubits = (
            logical_qubits + ancilla_qubits + control_qubits
        )

        # ---- Extract circuit depth metrics ----
        circuit_depth = constraints.get("circuit_layer_count")
        two_qubit_ratio = constraints.get("two_qubit_gate_ratio")
        adaptive = constraints.get("adaptive_circuit")

        # ---- Extract entanglement geometry ----
        required_connectivity = constraints.get("required_connectivity")
        non_local = constraints.get("non_local_interactions")
        reuse_possible = constraints.get("entanglement_reuse_possible")

        # ---- Hardware limits (observational snapshot) ----
        max_qubits = hardware.get("max_logical_qubits_supported")
        max_depth = hardware.get("max_circuit_depth_supported")
        max_two_qubit_ratio = hardware.get("max_two_qubit_gate_ratio")
        supported_connectivity = hardware.get("supported_connectivity")

        metrics_used = {
            "logical_qubits": logical_qubits,
            "ancilla_qubits": ancilla_qubits,
            "control_qubits": control_qubits,
            "total_logical_qubits": total_logical_qubits,
            "precision_bits": precision_bits,
            "circuit_layer_count": circuit_depth,
            "two_qubit_gate_ratio": two_qubit_ratio,
            "adaptive_circuit": adaptive,
            "required_connectivity": required_connectivity,
            "non_local_interactions": non_local,
            "entanglement_reuse_possible": reuse_possible,
            "hardware_max_logical_qubits": max_qubits,
            "hardware_max_circuit_depth": max_depth,
            "hardware_max_two_qubit_gate_ratio": max_two_qubit_ratio,
            "hardware_supported_connectivity": supported_connectivity
        }

        # ---- HARD ELIMINATION RULES ----

        # Logical qubit explosion
        if total_logical_qubits > max_qubits:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Total required logical qubits (including ancilla and "
                    "control) exceed realistic hardware-supported limits. "
                    "Quantum execution is infeasible under current NISQ bounds."
                ),
                eliminating_constraint="total_logical_qubits",
                minimal_change_to_flip=(
                    "Reduce logical/ancilla qubit requirements or target "
                    "future fault-tolerant hardware."
                ),
                metrics_used=metrics_used
            )

        # Circuit depth infeasibility
        if circuit_depth > max_depth:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Required circuit depth exceeds hardware-supported "
                    "coherence and execution limits."
                ),
                eliminating_constraint="circuit_layer_count",
                minimal_change_to_flip=(
                    "Reduce circuit depth or await lower-noise hardware."
                ),
                metrics_used=metrics_used
            )

        # Two-qubit gate dominance
        if two_qubit_ratio > max_two_qubit_ratio:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Two-qubit gate density exceeds reliable execution limits, "
                    "leading to unmanageable error accumulation."
                ),
                eliminating_constraint="two_qubit_gate_ratio",
                minimal_change_to_flip=(
                    "Reduce entangling gate usage or restructure algorithm."
                ),
                metrics_used=metrics_used
            )

        # Connectivity mismatch
        if required_connectivity not in supported_connectivity:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Required entanglement connectivity is not supported by "
                    "the target hardware topology."
                ),
                eliminating_constraint="required_connectivity",
                minimal_change_to_flip=(
                    "Adapt algorithm to supported connectivity or change hardware."
                ),
                metrics_used=metrics_used
            )

        # Adaptive circuits on NISQ
        if adaptive and not reuse_possible:
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Adaptive circuit structure without entanglement reuse "
                    "introduces prohibitive overhead on NISQ hardware."
                ),
                eliminating_constraint="adaptive_circuit",
                minimal_change_to_flip=(
                    "Eliminate adaptivity or enable entanglement reuse."
                ),
                metrics_used=metrics_used
            )

        # ---- PASS ----
        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation=(
                "Quantum logical qubit requirements, circuit depth, and "
                "entanglement geometry are within realistic hardware limits."
            ),
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics_used
        )
    

    