# Implementation Plan
## Task 11: Burn Rate Monitor — Deterministic Finance Engine with Thin LLM Layer

---

## 1. Implementation Phases & Milestones

### Phase 1: Environment, Dependencies & Core Data Models
- **Deliverables**:
  - `requirements.txt`: Minimal, robust production dependencies (`pandas`, `openpyxl`, `pydantic`, `typer`, `rich`, `pyyaml`, `jinja2`, `pytest`, `pytest-cov`).
  - `src/config.py`: Configuration loader for alert thresholds, benefits multipliers, rolling window sizes, and file paths.
  - `src/models/finance.py`: Strict Pydantic models for `Transaction`, `BudgetEntry`, `CashBalance`, `EmployeeRosterItem`, and `ConsolidatedFinancials`.
  - `src/models/alerts.py`: Pydantic models for `AlertRule`, `AlertSeverity`, and `TriggeredAlert`.
  - `src/models/audit.py`: Pydantic models for `AuditEvent`, `AuditChain`, and `CalculationAssumptions`.

### Phase 2: Excel Ingestion, Schema Normalization & Validation
- **Deliverables**:
  - `src/ingestion/excel_loader.py`: OpenPyXL & Pandas multi-sheet loader with sheet type classification.
  - `src/ingestion/schema_mapper.py`: Column name normalizer with 3-tier lookup:
    1. Schema cache (`config/schema_cache.json`).
    2. Fuzzy string matching.
    3. Thin LLM classification (with subsequent caching).
  - `src/ingestion/validator.py`: Integrity validation (date formats, negative cash checks, empty tables, currency symbol stripping).

### Phase 3: Deterministic Financial Calculation Engine
- **Deliverables**:
  - `src/engine/burn_rate.py`: Gross burn, net burn, rolling 3-month burn, month-over-month acceleration.
  - `src/engine/runway.py`: Liquid cash runway in months, sensitivity scenarios (base, conservative, zero-revenue), safe handling of zero/negative net burn.
  - `src/engine/headcount.py`: Fully loaded headcount costs, department breakdown, cost-per-head, open requisition run-rate impact.
  - `src/engine/variance.py`: Budget vs. Actual variance amounts and percentages, categorized as favorable or unfavorable.

### Phase 4: Rule-Based Alert Engine & Cryptographic Audit Ledger
- **Deliverables**:
  - `src/alerts/rule_evaluator.py`: Declarative rule evaluator evaluating runway thresholds, budget overrun thresholds, headcount ratios, and burn acceleration.
  - `config/alerts_config.yaml`: Default enterprise thresholds for critical, warning, and info alerts.
  - `src/audit/ledger.py`: Tamper-evident append-only audit ledger with SHA-256 hash chaining.

### Phase 5: Thin Cognitive LLM Layer
- **Deliverables**:
  - `src/llm/claude_runner.py`: Subprocess execution of `claude -p` using `CLAUDE_KEY` environment variable.
  - `src/llm/prompt_templates.py`: Structured prompt templates with static, read-only financial tables (ensuring zero-math hallucination).
  - `src/llm/narrative.py`: Executive variance narrative synthesis and alert brief drafting.
  - `src/llm/fallback.py`: High-quality deterministic heuristic narrative generator for offline and non-LLM execution.

### Phase 6: Presentation, Reporting & CLI
- **Deliverables**:
  - `src/reporting/terminal_view.py`: Rich visual terminal dashboard with KPI metric panels, variance tables, and color-coded alert badges.
  - `src/reporting/markdown_export.py`: Jinja2 executive summary report generator.
  - `src/reporting/json_export.py`: Machine-readable JSON output for automated pipelines.
  - `src/main.py`: Typer CLI entrypoint supporting `--file`, `--config`, `--export-json`, `--export-md`, `--no-llm`, and `--audit-verify`.

### Phase 7: Testing & Verification
- **Deliverables**:
  - `tests/test_ingestion.py`: Parsing standard, messy, and multi-sheet Excel files.
  - `tests/test_burn_calculations.py`: 100% precision tests for gross burn, net burn, rolling averages, and runway edge cases (zero/negative burn).
  - `tests/test_headcount.py`: Headcount cost allocations, benefits multipliers, open role forecasting.
  - `tests/test_variance.py`: Budget variance calculations, unbudgeted spend edge cases.
  - `tests/test_alerts.py`: Threshold breach evaluation and severity assignments.
  - `tests/test_llm_layer.py`: Schema mapping and narrative generation with mock CLI and fallback.
  - `tests/test_audit_ledger.py`: Hash-chain verification and tampering detection tests.

### Phase 8: Documentation, Sample Dataset & Submission Readiness
- **Deliverables**:
  - `data/sample_finances.xlsx`: Realistic multi-sheet corporate financial model.
  - `docs/README.md`: Concise 2-page executive summary, architecture diagram, methodology, and sample evaluation output.
  - `run.yaml`: Working, non-interactive, idempotent setup, run, and test commands.
