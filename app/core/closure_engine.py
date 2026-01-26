from app.core.verdicts import FinalVerdict
from app.domains.base import DomainVerdict


class ConstraintClosureEngine:
    def __init__(self, domains):
        self.domains = sorted(domains, key=lambda d: d.execution_order)

    def evaluate(self, input_data, observation_context):
        domain_results = []
        research_only_flag = False

        for domain in self.domains:
            result = domain.evaluate(input_data, observation_context)
            domain_results.append(result)

            if result.verdict == DomainVerdict.HARD_FAIL:
                return FinalVerdict.no_go(domain_results)

            if result.verdict == DomainVerdict.RESEARCH_ONLY:
                research_only_flag = True

        if research_only_flag:
            return FinalVerdict.research_track(domain_results)

        return FinalVerdict.strategic_quantum_shift(domain_results)
    
    