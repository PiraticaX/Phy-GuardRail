from app.domains.base import ConstraintDomain, DomainResult, DomainVerdict

class ProblemOntologyDomain(ConstraintDomain):
    domain_id = "DOMAIN_I_PROBLEM_ONTOLOGY"
    execution_order = 1

    def evaluate(self, input_data, observation_context):
        constraints = input_data.constraints

        problem_type = constraints.get("problem_type")
        classical_scalability = constraints.get("classical_scalability_limit")

        metrics = {
            "problem_type": problem_type,
            "classical_scalability_limit": classical_scalability
        }

        if classical_scalability == "within_limits":
            return DomainResult(
                domain_id=self.domain_id,
                verdict=DomainVerdict.HARD_FAIL,
                explanation=(
                    "Problem does not exceed known classical scalability limits. "
                    "Quantum path eliminated at ontology stage."
                ),
                eliminating_constraint="classical_scalability_limit",
                minimal_change_to_flip="Demonstrate super-polynomial classical blowup",
                metrics_used=metrics
            )

        return DomainResult(
            domain_id=self.domain_id,
            verdict=DomainVerdict.PASS,
            explanation="Problem exceeds classical scalability limits.",
            eliminating_constraint=None,
            minimal_change_to_flip=None,
            metrics_used=metrics
        )
    
    