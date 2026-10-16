"""Prompt templates for grounded LLM explanations and alert drafting."""

from typing import List
from src.engine.consolidator import FinancialSummary
from src.models.alerts import TriggeredAlert


def build_variance_narrative_prompt(summary: FinancialSummary) -> str:
    """Construct an evidence-grounded prompt for executive variance narrative generation."""
    sym = summary.assumptions.get("currency_symbol", "$")
    burn = summary.burn_metrics
    runway = summary.runway_metrics
    hc = summary.headcount_metrics
    var = summary.variance_analysis

    # Top unfavorable departments
    unfavorable_depts = [d for d in var.department_variances if d.status in ["UNFAVORABLE", "UNBUDGETED"]]
    unfavorable_depts.sort(key=lambda x: x.variance_amount, reverse=True)
    top_depts = unfavorable_depts[:3]

    dept_lines = []
    for d in top_depts:
        dept_lines.append(
            f"- {d.name}: Budget {sym}{d.budgeted:,.2f}, Actual {sym}{d.actual:,.2f}, Overrun +{sym}{d.variance_amount:,.2f} (+{d.variance_pct:.1f}%) [{d.status}]"
        )
    dept_section = "\n".join(dept_lines) if dept_lines else "None (All departments on or below budget)."

    prompt = f"""You are an expert Chief Financial Officer (CFO) advisor reviewing the monthly corporate financial package.
CRITICAL CONSTRAINT: You must NEVER calculate, invent, extrapolate, or alter any numbers. All financial figures must come strictly from the verified table below.

=== DETERMINISTIC FINANCIAL SUMMARY ({summary.period}) ===
- Gross Burn Rate: {sym}{burn.current_gross_burn:,.2f}
- Net Burn Rate: {sym}{burn.current_net_burn:,.2f}
- Cash Inflows: {sym}{burn.inflows:,.2f}
- Rolling 3-Month Net Burn: {sym}{burn.rolling_net_burn:,.2f}
- Month-over-Month Net Burn Change: {f"+{burn.mom_net_burn_change_pct:.1f}%" if burn.mom_net_burn_change_pct is not None else "N/A"}
- Liquid Cash Balance: {sym}{runway.current_cash_balance:,.2f}
- Cash Runway Remaining: {runway.formatted_runway}
- Active Employees: {hc.total_active_employees} (Open Roles: {hc.total_open_requisitions})
- Loaded Monthly Headcount Spend: {sym}{hc.loaded_monthly_payroll:,.2f} ({hc.headcount_gross_burn_ratio*100:.1f}% of Gross Burn)
- Overall Budget Variance: Actual {sym}{var.total_actual:,.2f} vs Budget {sym}{var.total_budget:,.2f} (Variance: +{sym}{var.total_variance_amount:,.2f}, +{var.total_variance_pct:.1f}%)

Top Departmental Overruns:
{dept_section}

=== INSTRUCTIONS ===
Write a concise, professional 2-paragraph Executive Variance Narrative:
Paragraph 1: Synthesize the current burn trajectory, runway safety margin, and how headcount spend influences the burn rate.
Paragraph 2: Highlight key departmental or operational variances driving the delta between budget and actuals, noting their strategic impact.
Do not use bullet points or marketing jargon. Keep the tone analytical, disciplined, and objective.
"""
    return prompt.strip()


def build_alert_brief_prompt(summary: FinancialSummary, alerts: List[TriggeredAlert]) -> str:
    """Construct prompt for drafting an alert dispatch notification."""
    alert_lines = [f"[{a.severity.value}] {a.title}: {a.message} (Threshold: {a.threshold})" for a in alerts]
    alerts_text = "\n".join(alert_lines)

    prompt = f"""You are an executive finance assistant drafting an urgent briefing for the Executive Committee.
Based on the following triggered financial alerts for {summary.period}:

{alerts_text}

Provide:
1. An Executive Alert Summary (3 sentences maximum).
2. Exactly 3 strategic inquiry questions that the CFO or CEO should pose to department leaders during the upcoming operating review.
Do not invent any new statistics or metrics.
"""
    return prompt.strip()
