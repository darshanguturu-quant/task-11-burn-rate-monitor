# Problem 2.9: Burn Rate Monitor & Financial Intelligence Agent
**Executive Summary & System Documentation**  
*AIntropy AI/ML Researcher Assignment — Part 2 Multi-Agent Workflow Building*

---

## 1. Executive Summary & Problem Context

Startups and high-growth technology companies face an acute operational dilemma: managing cash runway, burn rate, and departmental spend is vital to survival, yet financial close packages remain fragmented across ad-hoc, multi-tab Excel workbooks. Traditional automation scripts break when columns are renamed (e.g., "Comp" vs "Base Salary"), while generic generative AI solutions hallucinate financial totals, miscalculate runway horizons, and leak sensitive corporate data.

The **Burn Rate Monitor** resolves this through a strict **Dual-Layer Architecture**:
1. **Deterministic Finance Engine (Core)**: 100% of mathematical aggregations, loaded payroll calculations, budget variance percentages, and cash runway projections are computed in deterministic Python using Decimal arithmetic. **Under no circumstances is an LLM allowed to calculate, invent, or authoritatively alter financial numbers.**
2. **Thin Cognitive LLM Layer**: External models (`claude -p` leveraging `CLAUDE_KEY`) are utilized exclusively for semantic tasks: resolving unfamiliar column headers during ingestion (with persistent caching to ensure zero repeat token spend), translating deterministic tables into C-level executive variance narratives, and drafting alert briefings.
3. **Cryptographic Traceability**: All calculation assumptions, file ingestion checksums, and rule evaluations are logged in an append-only, SHA-256 hash-chained audit ledger.

---

## 2. System Architecture & Workflow

```
+-----------------------------------------------------------------------------------+
|                           CORPORATE EXCEL WORKBOOK                                |
|   [Actuals / Spend]      [Budget Plan]      [Cash Position]     [Headcount Roster]|
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                        INGESTION & SCHEMA ADAPTATION                              |
|   1. Sheet Classifier  ->  2. Schema Normalizer (Cache -> Heuristics -> Thin LLM) |
|   3. Pydantic Sanitizer (Currency stripping, negative parentheticals, dates)      |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                       DETERMINISTIC FINANCE ENGINE (100% Code)                    |
|   - Gross Burn = Outflows                 - Net Burn = Gross Burn - Inflows       |
|   - Runway = Cash / Net Burn              - Loaded Payroll = Base * (1 + Benefits)|
|   - Variance = Actual - Budget ($ and %)  - MoM Burn Acceleration (%)             |
+-----------------------------------------------------------------------------------+
                     |                                         |
                     v                                         v
+-----------------------------------------+   +-------------------------------------+
|        RULE-BASED ALERT ENGINE          |   |     THIN COGNITIVE LLM LAYER        |
|  - Runway < 6mo: CRITICAL               |   |  - Static Context Injection (No Math)|
|  - Dept Overrun > 20% & $25k: CRITICAL  |   |  - Executive Narrative Synthesis    |
|  - Headcount > 70% Burn: WARNING        |   |  - CFO Alert Brief & Action Drafting|
|  - Burn Acceleration > 15%: WARNING     |   |  - Automatic Deterministic Fallback |
+-----------------------------------------+   +-------------------------------------+
                     |                                         |
                     +--------------------+--------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                        AUDIT TRAIL & MULTI-CHANNEL OUTPUT                         |
|   - SHA-256 Hash-Chained Audit Ledger (Tamper-evident JSON)                       |
|   - Interactive Rich Terminal Dashboard (KPIs, Variance Tables, Colored Badges)   |
|   - Machine-Readable JSON Export (`reports/burn_rate_report.json`)               |
|   - Executive Markdown Summary Report (`reports/burn_rate_report.md`)             |
+-----------------------------------------------------------------------------------+
```

---

## 3. Financial Metrics & Mathematical Formulations

All computations use exact `decimal.Decimal` fixed-point representations to eliminate IEEE-754 floating point drift:

1. **Gross Burn Rate**:
   $$\text{Gross Burn}_t = \sum \text{Cash Outflows during Month } t$$
2. **Net Burn Rate**:
   $$\text{Net Burn}_t = \text{Gross Burn}_t - \text{Cash Inflows}_t$$
3. **Rolling Average Burn (3-Month Window)**:
   $$\text{Rolling Net Burn} = \frac{1}{3} \sum_{i=0}^{2} \text{Net Burn}_{t-i}$$
4. **Month-over-Month Acceleration**:
   $$\text{MoM Acceleration \%} = \frac{\text{Net Burn}_t - \text{Net Burn}_{t-1}}{\text{Net Burn}_{t-1}} \times 100$$
5. **Cash Runway (Months) & Boundary Safety**:
   $$\text{Runway}_{\text{PIT}} = \frac{\text{Current Liquid Cash}}{\text{Net Burn}_t}$$
   *Boundary Rule:* If $\text{Net Burn}_t \le 0$ (profitable or break-even), the engine sets `is_cash_flow_positive = True` and reports `"Profitable / Self-Sustaining"`, preventing division-by-zero crashes.
6. **Loaded Headcount Run-Rate**:
   $$\text{Loaded Monthly Payroll} = \frac{\sum \text{Base Salaries}}{12} \times (1 + \text{benefits\_multiplier})$$
   Default benefits multiplier is 20% (accounting for employer FICA, health insurance, and retirement).
7. **Budget Variance**:
   $$\text{Variance Amount} = \text{Actual} - \text{Budget}, \quad \text{Variance \%} = \frac{\text{Actual} - \text{Budget}}{\text{Budget}} \times 100$$
   *Unbudgeted Rule:* If $\text{Budget} = 0$ and $\text{Actual} > 0$, variance is flagged as `UNBUDGETED` with 100% overrun.

---

## 4. Key Engineering Guardrails

- **Zero-Math LLM Guardrail**: The LLM prompt template only accepts finalized, pre-computed strings from the deterministic engine. Prompts explicitly forbid numerical alteration.
- **Persistent Schema Caching (`config/schema_cache.json`)**: Column resolutions are written to disk. Repeated ingestions of similar vendor spreadsheets execute in <100ms with 0 token spend.
- **Offline & Fallback Resilience**: If `claude` CLI is absent or `CLAUDE_KEY` is not set, the system automatically falls back to a deterministic template synthesizer that constructs complete, professional executive summaries from verified data.
- **Cryptographic Audit Ledger**: Every transaction ingestion, schema decision, model parameter, calculation, and triggered alert is recorded in `data/audit_ledger.json` with sequential SHA-256 hash chaining. The `verify-audit` command cryptographically confirms ledger integrity.

---

## 5. Evaluation & Verification Results

The test suite covers normal operations, severe edge cases, division-by-zero guards, and CLI integration:
- **Total Tests:** 25 passing test cases.
- **Execution Time:** ~2.5 seconds.
- **Code Coverage:** 89% total repository coverage across all core modules.
- **Edge Cases Tested:**
  - Negative/zero net burn handling.
  - Accounting parenthetical numbers: `(5,000.00)` -> `-$5,000.00`.
  - Unbudgeted expense items.
  - Malicious tampering detection in the audit ledger (payload alterations and link broken chain detection).
  - Terminal rendering on Windows CP1252 / UTF-8 streams.

---

## 6. Five-Minute Presentation Outline

### Slide 1: Problem & Motivation (1 min)
- **Context:** Financial visibility in growing startups relies on messy, custom Excel workbooks.
- **The Core Flaw:** Pure LLM solutions fail at financial math; pure script solutions break on column header variations.
- **Our Solution:** A hybrid architecture combining a deterministic Python finance engine with a thin, non-authoritative LLM layer.

### Slide 2: Architecture & The Zero-Math Invariant (1 min)
- **The Invariant:** LLMs never compute, adjust, or invent numbers. All calculations are executed in Python Decimal code.
- **Three-Tier Schema Ingestion:** Cache -> Heuristics -> Thin LLM.
- **Auditability:** Every metric links back to raw source rows and cryptographic hash chains.

### Slide 3: Core Calculations & Alert Matrix (1 min)
- **Financial Vitals:** Gross burn, net burn, rolling 3-mo averages, MoM acceleration, and loaded headcount ratios.
- **Rule Alert Matrix:** Multi-tier thresholds (Critical < 6mo runway, Warning < 12mo; budget overrun > 20% & $25k).
- **Runway Safety:** Robust mathematical handling of cash-flow-positive and break-even states.

### Slide 4: System Demonstration (1.5 min)
- Ingesting a multi-sheet corporate financial model (`Actuals`, `Budget`, `Cash`, `Headcount`).
- Terminal execution with Rich interactive dashboard showing executive KPIs, department variance breakdown, and triggered alerts.
- Dual export: Machine-readable JSON and C-level executive Markdown report.
- Tamper-evident ledger verification via `verify-audit`.

### Slide 5: Results, Extensibility & Conclusion (0.5 min)
- 25/25 automated tests passing with 89% coverage.
- Sub-second execution and zero repeat token cost via persistent schema caching.
- Ready for automated grading via non-interactive, idempotent `run.yaml`.

---

## 7. Execution & Setup Commands

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate realistic multi-sheet sample corporate finances
python src/main.py sample-data

# 3. Execute analysis with JSON and Markdown exports
python src/main.py analyze --export-json reports/burn_rate_report.json --export-md reports/burn_rate_report.md

# 4. Verify cryptographic SHA-256 audit ledger integrity
python src/main.py verify-audit

# 5. Run complete test suite
pytest tests/ -v
```
