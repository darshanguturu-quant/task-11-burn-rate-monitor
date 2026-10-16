"""Rule-based alert evaluation engine based on deterministic financial thresholds."""

from typing import Any, Dict, List, Optional
from src.config import Settings
from src.engine.consolidator import FinancialSummary
from src.models.alerts import AlertCategory, AlertSeverity, TriggeredAlert


class RuleAlertEvaluator:
    """Evaluates declarative alert policies against computed financial vitals."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.rules: Dict[str, Any] = self.settings.rules

    def evaluate(self, summary: FinancialSummary) -> List[TriggeredAlert]:
        """Run all configured rule checks against the financial summary."""
        alerts: List[TriggeredAlert] = []

        alerts.extend(self._check_runway(summary))
        alerts.extend(self._check_budget_variances(summary))
        alerts.extend(self._check_headcount_concentration(summary))
        alerts.extend(self._check_burn_acceleration(summary))

        return alerts

    def _check_runway(self, summary: FinancialSummary) -> List[TriggeredAlert]:
        alerts: List[TriggeredAlert] = []
        rule_cfg = self.rules.get("runway", {})
        crit_thresh = float(rule_cfg.get("critical_threshold_months", 6.0))
        warn_thresh = float(rule_cfg.get("warning_threshold_months", 12.0))

        runway_months = summary.runway_metrics.runway_months_point_in_time
        curr_cash = summary.runway_metrics.current_cash_balance
        sym = summary.assumptions.get("currency_symbol", "$")

        if summary.runway_metrics.is_cash_flow_positive:
            return alerts

        if runway_months <= crit_thresh:
            alerts.append(
                TriggeredAlert(
                    id=f"RUNWAY-CRIT-{summary.period}",
                    category=AlertCategory.RUNWAY,
                    severity=AlertSeverity.CRITICAL,
                    title="Critical Runway Depletion",
                    message=(
                        f"At current net burn, cash reserves of {sym}{curr_cash:,.2f} will be exhausted "
                        f"in {runway_months:.1f} months, breaching the critical {crit_thresh:.1f}-month threshold."
                    ),
                    metric_name="runway_months_point_in_time",
                    metric_value=f"{runway_months:.1f} months",
                    threshold=f"<= {crit_thresh:.1f} months",
                    recommended_action="Freeze non-essential expenditures immediately and trigger emergency financing or restructuring discussions.",
                )
            )
        elif runway_months <= warn_thresh:
            alerts.append(
                TriggeredAlert(
                    id=f"RUNWAY-WARN-{summary.period}",
                    category=AlertCategory.RUNWAY,
                    severity=AlertSeverity.WARNING,
                    title="Runway Threshold Warning",
                    message=(
                        f"Estimated runway of {runway_months:.1f} months has entered the warning horizon "
                        f"(<= {warn_thresh:.1f} months)."
                    ),
                    metric_name="runway_months_point_in_time",
                    metric_value=f"{runway_months:.1f} months",
                    threshold=f"<= {warn_thresh:.1f} months",
                    recommended_action="Initiate formal capital planning or evaluate hiring pace adjustment within the next 30 days.",
                )
            )
        return alerts

    def _check_budget_variances(self, summary: FinancialSummary) -> List[TriggeredAlert]:
        alerts: List[TriggeredAlert] = []
        rule_cfg = self.rules.get("budget_variance", {})
        warn_pct = float(rule_cfg.get("warning_pct", 10.0))
        warn_min = float(rule_cfg.get("warning_min_amount", 10000.0))
        crit_pct = float(rule_cfg.get("critical_pct", 20.0))
        crit_min = float(rule_cfg.get("critical_min_amount", 25000.0))
        sym = summary.assumptions.get("currency_symbol", "$")

        for dept in summary.variance_analysis.department_variances:
            amt = float(dept.variance_amount)
            pct = dept.variance_pct

            if amt >= crit_min and pct >= crit_pct:
                alerts.append(
                    TriggeredAlert(
                        id=f"VAR-DEPT-CRIT-{dept.name}-{summary.period}",
                        category=AlertCategory.BUDGET_VARIANCE,
                        severity=AlertSeverity.CRITICAL,
                        title=f"Severe Department Budget Overrun: {dept.name}",
                        message=(
                            f"{dept.name} exceeded its allocated budget by {sym}{amt:,.2f} (+{pct:.1f}%), "
                            f"breaching critical limits ({crit_pct:.0f}% / {sym}{crit_min:,.0f})."
                        ),
                        metric_name="department_variance",
                        metric_value=f"+{sym}{amt:,.2f} (+{pct:.1f}%)",
                        threshold=f">= +{crit_pct:.0f}% and >= {sym}{crit_min:,.0f}",
                        target_entity=dept.name,
                        recommended_action=f"Mandate an immediate line-item expenditure audit for {dept.name} leadership.",
                    )
                )
            elif amt >= warn_min and pct >= warn_pct:
                alerts.append(
                    TriggeredAlert(
                        id=f"VAR-DEPT-WARN-{dept.name}-{summary.period}",
                        category=AlertCategory.BUDGET_VARIANCE,
                        severity=AlertSeverity.WARNING,
                        title=f"Department Budget Warning: {dept.name}",
                        message=f"{dept.name} is {sym}{amt:,.2f} (+{pct:.1f}%) over budget.",
                        metric_name="department_variance",
                        metric_value=f"+{sym}{amt:,.2f} (+{pct:.1f}%)",
                        threshold=f">= +{warn_pct:.0f}% and >= {sym}{warn_min:,.0f}",
                        target_entity=dept.name,
                        recommended_action=f"Review discretionary vendor contracts and cloud/tooling spend in {dept.name}.",
                    )
                )
        return alerts

    def _check_headcount_concentration(self, summary: FinancialSummary) -> List[TriggeredAlert]:
        alerts: List[TriggeredAlert] = []
        rule_cfg = self.rules.get("headcount_concentration", {})
        warn_ratio = float(rule_cfg.get("warning_ratio", 0.70))
        crit_ratio = float(rule_cfg.get("critical_ratio", 0.85))

        ratio = summary.headcount_metrics.headcount_gross_burn_ratio
        ratio_pct = ratio * 100

        if ratio >= crit_ratio:
            alerts.append(
                TriggeredAlert(
                    id=f"HC-CONC-CRIT-{summary.period}",
                    category=AlertCategory.HEADCOUNT,
                    severity=AlertSeverity.CRITICAL,
                    title="Critical Headcount Cost Concentration",
                    message=(
                        f"Fully loaded personnel costs constitute {ratio_pct:.1f}% of total monthly gross burn, "
                        f"exceeding safe operating bounds ({crit_ratio*100:.0f}%)."
                    ),
                    metric_name="headcount_gross_burn_ratio",
                    metric_value=f"{ratio_pct:.1f}%",
                    threshold=f">= {crit_ratio*100:.0f}%",
                    recommended_action="Halt pending offer letters and evaluate compensation restructure to preserve liquidity.",
                )
            )
        elif ratio >= warn_ratio:
            alerts.append(
                TriggeredAlert(
                    id=f"HC-CONC-WARN-{summary.period}",
                    category=AlertCategory.HEADCOUNT,
                    severity=AlertSeverity.WARNING,
                    title="Elevated Headcount Cost Concentration",
                    message=f"Personnel expenditure represents {ratio_pct:.1f}% of total monthly gross burn.",
                    metric_name="headcount_gross_burn_ratio",
                    metric_value=f"{ratio_pct:.1f}%",
                    threshold=f">= {warn_ratio*100:.0f}%",
                    recommended_action="Benchmark hiring plans against top-line revenue targets before approving additional headcount.",
                )
            )
        return alerts

    def _check_burn_acceleration(self, summary: FinancialSummary) -> List[TriggeredAlert]:
        alerts: List[TriggeredAlert] = []
        rule_cfg = self.rules.get("burn_acceleration", {})
        warn_pct = float(rule_cfg.get("warning_pct", 15.0))
        crit_pct = float(rule_cfg.get("critical_pct", 30.0))

        mom_change = summary.burn_metrics.mom_net_burn_change_pct
        if mom_change is None:
            return alerts

        if mom_change >= crit_pct:
            alerts.append(
                TriggeredAlert(
                    id=f"BURN-ACCEL-CRIT-{summary.period}",
                    category=AlertCategory.BURN_ACCELERATION,
                    severity=AlertSeverity.CRITICAL,
                    title="Severe Month-over-Month Burn Acceleration",
                    message=f"Net burn surged by +{mom_change:.1f}% compared to the prior period.",
                    metric_name="mom_net_burn_change_pct",
                    metric_value=f"+{mom_change:.1f}%",
                    threshold=f">= +{crit_pct:.0f}%",
                    recommended_action="Investigate unplanned cash disbursements and reconcile sudden expense increases.",
                )
            )
        elif mom_change >= warn_pct:
            alerts.append(
                TriggeredAlert(
                    id=f"BURN-ACCEL-WARN-{summary.period}",
                    category=AlertCategory.BURN_ACCELERATION,
                    severity=AlertSeverity.WARNING,
                    title="Burn Acceleration Warning",
                    message=f"Net burn increased by +{mom_change:.1f}% month-over-month.",
                    metric_name="mom_net_burn_change_pct",
                    metric_value=f"+{mom_change:.1f}%",
                    threshold=f">= +{warn_pct:.0f}%",
                    recommended_action="Monitor upcoming monthly cash flows to verify if the burn spike is transient or persistent.",
                )
            )
        return alerts
