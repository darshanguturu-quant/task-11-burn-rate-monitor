# Product Requirements Document (PRD)
## Task 11: Burn Rate Monitor — Deterministic Finance Engine with Thin LLM Layer

---

## 1. Executive Summary & Objective

The **Burn Rate Monitor** is an enterprise-grade financial intelligence agent designed to ingest corporate Excel budgets, actual expenditures, and headcount rosters, compute critical financial vitals (Gross Burn, Net Burn, Runway, Headcount Costs, and Budget Variances) with 100% deterministic precision, and deliver actionable executive alerts and CFO-ready narrative explanations.

In early-stage and high-growth companies, financial visibility is often fragmented across bespoke Excel workbooks with varying schemas, departmental naming conventions, and inconsistent formulas. Traditional automation either breaks on minor column renames or relies recklessly on generative LLMs that hallucinate numbers, miscalculate runway, or invent balance figures.

To solve this, the **Burn Rate Monitor** enforces an uncompromising **Dual-Layer Architecture**:
1. **Deterministic Finance Engine (Core)**: 100% of arithmetic, aggregations, variance percentages, headcount rollups, and runway projections are computed in deterministic Python code using Pandas, OpenPyXL, and Decimal precision. An LLM is **never** permitted to calculate, invent, or authoritatively alter any financial figures.
2. **Thin Cognitive LLM Layer**: The LLM is restricted to semantic understanding tasks:
   - Disambiguating unfamiliar column headers during Excel ingestion (with schema caching to eliminate redundant LLM calls).
   - Drafting executive variance explanations that synthesize deterministic math into plain-English management summaries.
   - Drafting contextual alert briefings for CFOs and leadership when rule-based budget thresholds are breached.
3. **Auditability & Traceability**: Complete recording of calculation assumptions (e.g., rolling averages, tax multiplier assumptions), data validation logs, and a tamper-evident audit trail.

### Primary Success Metrics
- **Mathematical Accuracy**: 100.0% precision in financial calculations. Zero floating-point drift or hallucinated figures.
- **Schema Adaptability**: Successfully maps >90% of diverse Excel column variants (e.g., "Comp", "Base Salary", "Gross Wages") using cached schemas and thin LLM assistance.
- **Execution Speed**: Sub-second (<500ms) ingestion and deterministic calculation for typical startup financial models (up to 50,000 rows); <3s when LLM narrative generation is enabled.
- **Operational Cost & Efficiency**: Zero token spend on repeat file structures via persistent schema caching; <$0.02 total token spend per new workbook analysis.
- **Auditable Integrity**: 100% of calculated values linked to specific source sheet rows, timestamped assumptions, and deterministic formulas.

---

## 2. User Personas & Workflows

| Persona | Core Need | Typical Workflow |
| :--- | :--- | :--- |
| **Chief Financial Officer (CFO)** | High-level runway visibility, burn acceleration trends, and variance breakdown. | Reviews executive summary report, monitors critical runway threshold alerts, checks sensitivity scenarios. |
| **Finance Director / Controller** | Ingestion of raw monthly Excel close packages; department-level budget vs. actual variance analysis. | Ingests monthly Excel workbook; reviews auto-mapped columns; inspects line-item overruns; exports structured reports. |
| **Department Head (Eng, Sales, G&A)** | Visibility into team-specific budget utilization and open headcount cost impacts. | Receives department alert briefs and narrative explanations for unplanned expenditure spikes (e.g., cloud hosting, recruitment fees). |
| **Board / Investors** | Verifiable burn multiple, runway remaining, and headcount efficiency metrics. | Receives standardized Markdown/PDF financial summaries with deterministic proof and audit trails. |

---

## 3. Scope of System Capabilities

### 3.1 Excel Ingestion & Schema Adaptation
- Ingests single-sheet or multi-sheet Excel workbooks (`.xlsx`, `.xls`, `.xlsm`) using Pandas and OpenPyXL.
- Automatically identifies and classifies relevant sheets:
  - **Operating Expenses / Actuals**: Date, Department, Category, Vendor/Description, Amount.
  - **Budget / Projections**: Planned expenses per department and period.
  - **Cash & Liquidity**: Bank balances, liquid investments, monthly opening/closing cash.
  - **Headcount / Roster**: Employee ID/Name, Department, Role, Base Salary, Start Date, Status (Active/Terminated/Open).
- **Intelligent Column Mapping**:
  - Normalizes canonical concepts across varied nomenclature (e.g., `["payroll", "salaries", "gross_pay", "personnel"]` -> `headcount_expense`).
  - Consults local cached schema dictionary first.
  - Falls back to `claude -p` (or deterministic heuristic fallback) for unrecognized headers, subsequently caching the mapping.

### 3.2 Deterministic Financial Calculations
All calculations adhere to strict GAAP / operational finance definitions:
1. **Gross Burn Rate**:
   $$\text{Gross Burn} = \sum \text{Cash Outflows during Period}$$
2. **Net Burn Rate**:
   $$\text{Net Burn} = \text{Gross Burn} - \text{Cash Inflows (Revenue, Interest, Non-dilutive Capital)}$$
3. **Cash Runway (Months)**:
   $$\text{Runway} = \frac{\text{Current Liquid Cash Balance}}{\text{Net Burn Rate}}$$
   - Handles zero net burn (cash flow neutral) and negative net burn (profitable) without divide-by-zero errors.
   - Calculates 1-month current burn runway, 3-month rolling average runway, and 6-month projected runway.
4. **Headcount & People Costs**:
   - Total Headcount Spend = Salaries + Benefits + Employer Taxes + Equity Compensation.
   - Headcount % of Total Burn = $(\text{Total Headcount Cost} / \text{Gross Burn}) \times 100$.
   - Fully loaded cost per employee by department and level.
   - Open requisition run-rate impact forecasting.
5. **Budget Variance Analysis**:
   - Variance Amount = $\text{Actual} - \text{Budget}$.
   - Variance Percentage = $\frac{\text{Actual} - \text{Budget}}{\text{Budget}} \times 100$.
   - Favorable vs. Unfavorable classification (e.g., Expense Actual > Budget is Unfavorable).

### 3.3 Configurable Rule-Based Alert Engine
- **Runway Alerts**:
  - `CRITICAL`: Runway < 6 months.
  - `WARNING`: Runway < 12 months.
  - `INFO`: Runway between 12 and 18 months.
- **Burn Acceleration Alerts**:
  - Net burn increased by >15% compared to preceding month or 3-month rolling average.
- **Department Variance Alerts**:
  - Any department exceeding budgeted spend by >10% or >$10,000.
- **Headcount Concentration Alerts**:
  - Headcount costs exceeding 75% of total operating expenses or unplanned hiring pace.
- **Customizable Thresholds**: Easily configured via `alerts_config.yaml` or CLI arguments.

### 3.4 Thin Cognitive LLM Layer
- **Schema Mapping Assistance**: Resolves obscure column headers when not found in cache.
- **Variance Narrative Explanation**: Transforms tabular variance data into a coherent 2-paragraph financial diagnosis highlighting root causes.
- **Executive Alert Drafting**: Crafts a crisp, actionable notification message for leadership summarizing the breach and suggesting 2–3 probing questions for department leads.
- **Zero-Math Guarantee**: Financial values are passed into prompt templates as static parameters; the LLM output is parsed and verified to ensure no numerical fabrications are introduced.

### 3.5 Assumption & Audit Logging
- Logs every calculation parameter (e.g., benefits loading factor: 20%, rolling window: 3 months).
- Generates an append-only, SHA-256 tamper-evident audit log of all imported workbooks, identified sheets, calculation results, and generated alerts.
- Emits dual output: structured machine-readable JSON (`burn_rate_report.json`) and formatted executive Markdown (`burn_rate_report.md`).
