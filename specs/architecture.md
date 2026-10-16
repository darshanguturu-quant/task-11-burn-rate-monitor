# System Architecture Document
## Task 11: Burn Rate Monitor — Deterministic Finance Engine with Thin LLM Layer

---

## 1. High-Level Architecture Overview

The system strictly decouples **Deterministic Financial Math** from **Cognitive Language Tasks**. The calculation engine operates entirely independently of external LLM services, ensuring 100% mathematical accuracy, zero hallucinations, and sub-second calculation performance.

```mermaid
graph TD
    subgraph Inputs
        A[Excel Workbook .xlsx] --> B[Excel Ingestion Layer]
        CFG[alerts_config.yaml] --> G[Rule Alert Evaluator]
    end

    subgraph "Ingestion & Schema Adaptation Layer"
        B --> B1[OpenPyXL Sheet Reader]
        B1 --> B2[Schema Column Normalizer]
        B2 -->|1. Hit| SC[(Schema Cache JSON)]
        B2 -->|2. Miss| H1[Fuzzy Heuristics]
        H1 -->|3. Ambiguous| LLM_MAP[Thin LLM Schema Mapper]
        LLM_MAP -->|Update| SC
        B2 --> B3[Pydantic Data Validator]
    end

    subgraph "Deterministic Finance Engine"
        B3 --> C1[Burn Rate Calculator]
        B3 --> C2[Cash Runway Estimator]
        B3 --> C3[Headcount Cost Engine]
        B3 --> C4[Budget Variance Analyzer]
        C1 & C2 & C3 & C4 --> D[Consolidated Financial Metrics Model]
    end

    subgraph "Rule-Based Alert Engine"
        D --> G
        G --> H[Triggered Alerts Collection]
    end

    subgraph "Thin Cognitive LLM Layer"
        D & H --> I[Prompt Assembly / Static Context]
        I --> J[Claude Runner 'claude -p']
        J --> K[Executive Variance Narrative & Alert Briefs]
    end

    subgraph "Audit & Traceability"
        B3 & D & H & K --> L[Audit Ledger Engine]
        L --> M[(SHA-256 Hash-Chained Audit Trail)]
    end

    subgraph "Outputs & Presentation"
        D & H & K --> O1[Rich Terminal Executive Dashboard]
        D & H & K --> O2[Executive Markdown Report]
        D & H & K --> O3[Machine-Readable JSON Summary]
    end
```

---

## 2. Component Breakdown & Data Flow

### 2.1 Ingestion & Schema Adaptation
1. **Multi-Sheet Detection**: The parser examines sheet names and header contents to detect:
   - `Actuals` / `Expenses` / `Transactions`
   - `Budget` / `Forecast`
   - `Cash` / `Balances` / `Bank`
   - `Headcount` / `Employees` / `Payroll`
2. **Column Alias Resolution**:
   - Column variants are matched against canonical targets:
     - Date: `["date", "month", "period", "tx_date", "timestamp"]`
     - Department: `["dept", "department", "cost_center", "team"]`
     - Category: `["category", "expense_type", "account", "line_item"]`
     - Amount: `["amount", "cost", "spend", "actual_spend", "usd"]`
     - Salary: `["salary", "base_pay", "annual_comp", "wages", "rate"]`
   - If an unfamiliar column header is encountered:
     - 1st attempt: Persistent local schema cache (`schema_cache.json`).
     - 2nd attempt: Levenshtein / fuzzy string similarity threshold (score >= 0.85).
     - 3rd attempt: Lightweight prompt to `claude -p` (e.g., *"Map these headers: ['T&E', 'Cloud Host'] to canonical categories"*).
     - Result is cached to ensure 0 repeat LLM calls.
3. **Data Cleaning & Validation**: Missing dates, malformed numbers, currency symbols (`$`, `€`, `,`), and empty rows are cleaned and coerced into strict Pydantic models.

### 2.2 Deterministic Financial Calculations
All numbers use exact `decimal.Decimal` calculations to prevent floating point issues.
1. **Burn Rates**:
   - Monthly Gross Burn: Sum of all cash outflows for each period.
   - Monthly Net Burn: $\text{Gross Burn} - \text{Inflows}$.
   - 3-Month Rolling Average Burn: Moving window mean of net burn over the last 3 completed periods.
   - MoM Acceleration: $\frac{\text{Net Burn}_t - \text{Net Burn}_{t-1}}{\text{Net Burn}_{t-1}} \times 100$.
2. **Runway Calculations**:
   - Point-in-Time Runway: $\text{Current Cash} / \text{Net Burn}_{\text{current}}$.
   - Average Runway: $\text{Current Cash} / \text{Net Burn}_{\text{3-month average}}$.
   - Defensive Runway: $\text{Current Cash} / \text{Gross Burn}_{\text{current}}$ (zero-revenue assumption).
   - Zero / Negative Burn Boundary: If Net Burn $\le 0$, runway is reported as infinite / self-sustaining (`"Profitable / Cash Flow Positive"`), avoiding division-by-zero crashes.
3. **Headcount & People Costs**:
   - Direct Payroll: Sum of base compensation across all active employees.
   - Loaded Benefits Multiplier (configurable, default 20%): Accounts for health insurance, 401(k), payroll taxes.
   - Fully Loaded Cost: $\text{Base Salary} \times (1 + \text{Benefits Multiplier})$.
   - Headcount Burn Ratio: $\text{Loaded Headcount Spend} / \text{Gross Burn}$.
   - Open Requisition Impact: Monthly run-rate addition for open roles planned in the budget.
4. **Budget Variance Analysis**:
   - Evaluated across two axes: Department (Engineering, Sales, G&A) and Category (Cloud Infrastructure, Marketing, Legal, Software Subscriptions).
   - Dollar Variance = $\text{Actual} - \text{Budget}$.
   - Percentage Variance = $\frac{\text{Actual} - \text{Budget}}{\text{Budget}} \times 100$.
   - Directional Significance: Flagged as `UNFAVORABLE` when expenses exceed budget by $> 5\%$, `FAVORABLE` when below budget.

### 2.3 Rule-Based Alert Evaluation
The alert engine evaluates declarative rule specifications defined in YAML:
- **Runway Threshold Rules**:
  - `months_remaining <= 6`: Severity `CRITICAL`
  - `6 < months_remaining <= 12`: Severity `WARNING`
- **Budget Overrun Rules**:
  - `variance_pct >= 15% AND variance_amount >= $10,000`: Severity `WARNING`
  - `variance_pct >= 25% AND variance_amount >= $25,000`: Severity `CRITICAL`
- **Headcount Cost Concentration**:
  - `headcount_burn_ratio >= 0.75`: Severity `WARNING`
- **Burn Acceleration**:
  - `mom_acceleration_pct >= 20%`: Severity `WARNING`

### 2.4 Thin Cognitive LLM Layer
- Invocations are strictly non-authoritative:
  1. Input: Static Markdown summary table of deterministic financial metrics and triggered alert messages.
  2. Prompt: Instructs the model to generate a concise, 2-paragraph executive narrative explaining what drove the variance and proposing questions the CFO should ask team leads.
  3. Grounding Verification: The engine cross-checks that the narrative does not contradict or fabricate financial values.
- Fallback: When `CLAUDE_KEY` is unset or offline, a deterministic template engine synthesizes clear, high-quality executive text from rule patterns.

### 2.5 Tamper-Evident Audit Ledger
- Records:
  - File digest (SHA-256 of ingested Excel).
  - Column mapping decisions and cache status.
  - Assumptions (tax/benefits multiplier, rolling window length).
  - All calculated financial outputs.
  - Rule evaluation results and triggered alert IDs.
- Each log entry contains a cryptographic hash of its payload combined with the preceding record's hash, forming an unbroken verifiable chain.
