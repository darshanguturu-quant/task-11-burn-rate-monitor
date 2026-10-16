"""Narrative generator coordinating Claude CLI execution and deterministic fallback."""

from typing import List, Optional
from src.engine.consolidator import FinancialSummary
from src.llm.claude_runner import ClaudeRunner
from src.llm.prompt_templates import build_alert_brief_prompt, build_variance_narrative_prompt
from src.models.alerts import TriggeredAlert


class NarrativeSynthesizer:
    """Generates executive summaries and alert briefings via LLM or deterministic fallback."""

    def __init__(self, runner: Optional[ClaudeRunner] = None):
        self.runner = runner or ClaudeRunner()

    def generate_variance_narrative(self, summary: FinancialSummary) -> str:
        """Produce 2-paragraph executive variance narrative."""
        # 1. Try Claude CLI if available
        if self.runner.is_available:
            prompt = build_variance_narrative_prompt(summary)
            narrative = self.runner.run_prompt(prompt)
            if narrative and len(narrative.strip()) > 80:
                return narrative.strip()

        # 2. Deterministic high-quality fallback narrative
        return self._generate_fallback_variance_narrative(summary)

    def generate_alert_brief(self, summary: FinancialSummary, alerts: List[TriggeredAlert]) -> str:
        """Produce alert briefing and leadership questions."""
        if not alerts:
            return "No critical or warning alerts were triggered. Financial metrics remain within budgeted tolerance bands."

        if self.runner.is_available:
            prompt = build_alert_brief_prompt(summary, alerts)
            brief = self.runner.run_prompt(prompt)
            if brief and len(brief.strip()) > 60:
                return brief.strip()

        return self._generate_fallback_alert_brief(summary, alerts)

    def _generate_fallback_variance_narrative(self, summary: FinancialSummary) -> str:
        sym = summary.assumptions.get("currency_symbol", "$")
        burn = summary.burn_metrics
        runway = summary.runway_metrics
        hc = summary.headcount_metrics
        var = summary.variance_analysis

        # Paragraph 1: Burn & Runway
        p1 = (
            f"During {summary.period}, the company operated with a Gross Burn Rate of {sym}{burn.current_gross_burn:,.2f} "
            f"and a Net Burn Rate of {sym}{burn.current_net_burn:,.2f} against cash inflows of {sym}{burn.inflows:,.2f}. "
            f"With liquid cash reserves standing at {sym}{runway.current_cash_balance:,.2f}, the current operating runway is "
            f"{runway.formatted_runway}. Fully loaded personnel expenditures totaled {sym}{hc.loaded_monthly_payroll:,.2f} "
            f"across {hc.total_active_employees} active employees, accounting for {hc.headcount_gross_burn_ratio*100:.1f}% "
            f"of total gross cash burn."
        )

        # Paragraph 2: Variances
        unfavorable = [d for d in var.department_variances if d.status in ["UNFAVORABLE", "UNBUDGETED"]]
        unfavorable.sort(key=lambda x: x.variance_amount, reverse=True)

        if unfavorable:
            top_overruns = ", ".join(
                [f"{d.name} (+{sym}{d.variance_amount:,.2f} or +{d.variance_pct:.1f}%)" for d in unfavorable[:2]]
            )
            p2 = (
                f"Overall period expenditure reached {sym}{var.total_actual:,.2f} against a planned budget of "
                f"{sym}{var.total_budget:,.2f}, resulting in an unfavorable variance of +{sym}{var.total_variance_amount:,.2f} "
                f"(+{var.total_variance_pct:.1f}%). Primary cost overruns were concentrated in {top_overruns}. "
                f"Close monitoring of these departmental commitments is advised to preserve cash horizon."
            )
        else:
            p2 = (
                f"Total period expenditure of {sym}{var.total_actual:,.2f} remained favorable compared to the allocated "
                f"budget of {sym}{var.total_budget:,.2f}, achieving net savings of {sym}{abs(var.total_variance_amount):,.2f} "
                f"({var.total_variance_pct:.1f}%). Operating units demonstrated strong fiscal discipline."
            )

        return f"{p1}\n\n{p2}"

    def _generate_fallback_alert_brief(self, summary: FinancialSummary, alerts: List[TriggeredAlert]) -> str:
        sym = summary.assumptions.get("currency_symbol", "$")
        crit_count = sum(1 for a in alerts if a.severity.value == "CRITICAL")
        warn_count = sum(1 for a in alerts if a.severity.value == "WARNING")

        brief_header = (
            f"Executive Alert Brief ({summary.period}): {len(alerts)} alert(s) triggered "
            f"({crit_count} Critical, {warn_count} Warning). Immediate leadership review is required "
            f"regarding runway sustainability and budget compliance."
        )

        questions = [
            f"1. What immediate line-item adjustments can be executed within affected departments to reverse cost overruns?",
            f"2. How does the projected hiring velocity for the {summary.headcount_metrics.total_open_requisitions} open requisitions impact runway over the next two quarters?",
            f"3. Are the observed cost spikes one-time non-recurring investments or structural shifts in the monthly operating run rate?",
        ]

        return f"{brief_header}\n\nRecommended CFO Inquiries:\n" + "\n".join(questions)
