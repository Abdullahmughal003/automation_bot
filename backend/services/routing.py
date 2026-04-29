from backend.services.memory import LeadData
from backend.utils.problem_patterns import canonical_pattern_names


_VALID_PATTERNS = frozenset(canonical_pattern_names())


class Router:
    def route(self, lead: LeadData) -> str:
        """
        Calculates the routing path for a lead.
        Returns: 'A', 'B', 'C', or None
        """
        # Revenue mapping to numeric thresholds
        revenue_map = {
            "under $2M": 1,
            "$2M-$10M": 2,
            "$10M-$50M": 3,
            "$50M+": 4
        }
        rev_val = revenue_map.get(lead.revenue, 0)
        
        # Check if we have the critical diagnostic fields
        critical_fields = [lead.industry, lead.revenue, lead.urgency, lead.bottleneck, lead.leadership]
        if any(f is None or f == "" for f in critical_fields):
            return None

        is_decision_maker = lead.decision_maker is True
        has_pattern = bool(
            lead.problem_pattern and lead.problem_pattern in _VALID_PATTERNS
        )
        
        target_industries = ["healthcare", "tech-enabled services", "healthtech", "digital health"]
        industry_lower = lead.industry.lower() if lead.industry else ""
        is_target_industry = any(target in industry_lower for target in target_industries)
        
        is_urgent = lead.urgency in ["this quarter", "next 6 months"]
        is_exploring = lead.urgency == "exploring"

        # PATH A - BOOK CALL
        if is_decision_maker and has_pattern and is_urgent and is_target_industry and rev_val >= 2:
            return "A"
            
        # PATH C - DISQUALIFY
        # IF: no clear problem OR wrong industry OR revenue < $2M OR not decision-maker
        if not has_pattern or not is_target_industry or rev_val == 1 or not is_decision_maker:
            return "C"

        # PATH B - NURTURE
        # IF: correct industry, problem exists, BUT: urgency exploring OR revenue slightly below
        if is_target_industry and has_pattern:
            if is_exploring or rev_val < 2:
                return "B"

        return "C" # Default to C if not meeting A or B

router = Router()
