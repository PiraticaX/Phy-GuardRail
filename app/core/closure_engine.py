from app.core.verdicts import FinalVerdict
from app.domains.base import DomainVerdict


FATAL_HARD_FAIL_DOMAINS = {
    "DOMAIN_I_PROBLEM_ONTOLOGY",
    "DOMAIN_II_CLASSICAL_CEILING",
    "DOMAIN_IV_DATA_INFORMATION_GEOMETRY",
    "DOMAIN_V_QUANTUM_RESOURCE_REQUIREMENTS",
}


class ConstraintClosureEngine:
    def __init__(self, domains):
        self.domains = sorted(domains, key=lambda d: d.execution_order)

    def evaluate(self, input_data, observation_context):
        domain_results = []
        research_only_flag = False

        for domain in self.domains:
            result = domain.evaluate(input_data, observation_context)
            domain_results.append(result)

            # Fatal hard failures → immediate NO_GO
            if (
                result.verdict == DomainVerdict.HARD_FAIL
                and result.domain_id in FATAL_HARD_FAIL_DOMAINS
            ):
                return FinalVerdict.no_go(domain_results)

            # Research signal (usually Domain VIII)
            if result.verdict == DomainVerdict.RESEARCH_ONLY:
                research_only_flag = True

        # If any research signal exists → RESEARCH_TRACK
        if research_only_flag:
            return FinalVerdict.research_track(domain_results)

        # Otherwise → Strategic shift (only if no fatal failures)
        return FinalVerdict.strategic_quantum_shift(domain_results)