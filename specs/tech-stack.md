# Technology Stack Specification
## Task 11: Burn Rate Monitor — Deterministic Finance Engine with Thin LLM Layer

---

## 1. Core Architecture Principles

1. **Deterministic Core**: All numerical aggregations, sums, variances, percentages, and runway forecasting are executed purely in Python code. No floating-point or generative approximations.
2. **Local & Autonomous**: Operates locally with standard Python libraries. Requires no heavy external databases or server infrastructure.
3. **Pluggable & Graceful LLM**: Interfaces via `claude -p` with full fallback to deterministic semantic heuristics when offline or without `CLAUDE_KEY`.
4. **Strict Data Validation**: Pydantic schemas enforce type-safety and range checks at every stage of data ingestion and report generation.

---

## 2. Component Technologies

| Layer | Library / Tool | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Language** | Python | 3.10+ | Primary runtime environment |
| **Data Ingestion** | `pandas` | >= 2.0.0 | High-performance tabular data extraction, date parsing, aggregation |
| **Excel Parsing** | `openpyxl` | >= 3.1.2 | Reading `.xlsx`, `.xlsm` workbooks, sheet detection, formula cell handling |
| **Data Models** | `pydantic` | >= 2.5.0 | Data validation, financial contract models, immutable schema definitions |
| **CLI & Formatting** | `typer` | >= 0.9.0 | Modern CLI arguments, subcommands, and flags |
| **Terminal Output** | `rich` | >= 13.0.0 | Executive dashboard tables, status bars, colored alert callouts in terminal |
| **Configuration** | `pyyaml` | >= 6.0.1 | Rule thresholds, alert configurations, column alias dictionary |
| **Templating** | `jinja2` | >= 3.1.2 | Generation of executive Markdown reports and CFO alert briefs |
| **LLM Interface** | `subprocess` / `shlex` | Standard Library | Invoking `claude -p` using `CLAUDE_KEY` environment variable |
| **Audit Ledger** | `hashlib` / `json` | Standard Library | Append-only SHA-256 cryptographic audit hash chaining |
| **Testing** | `pytest`, `pytest-cov` | >= 7.4.0 | Unit, property-based, edge-case, and integration tests |

---

## 3. Directory Layout

```
task-11-burn-rate-monitor/
├── README.md
├── run.yaml
├── requirements.txt
├── config/
│   ├── alerts_config.yaml         # Configurable alert thresholds
│   └── schema_cache.json          # Persistent column mapping cache
├── data/
│   └── sample_finances.xlsx       # Sample corporate multi-tab workbook
├── docs/
│   ├── README.md                  # Evaluation overview and 2-page executive writeup
│   └── architecture.md            # Extended architectural documentation
├── specs/
│   ├── prd.md                     # Product requirements document
│   ├── tech-stack.md              # Technology stack specification
│   ├── architecture.md            # System architecture and data flow
│   ├── rules.md                   # Development rules and invariants
│   ├── implementation.md          # Phased implementation plan
│   └── progress.md                # Task tracking and milestone status
├── src/
│   ├── __init__.py
│   ├── main.py                    # Typer CLI entrypoint
│   ├── config.py                  # Settings, thresholds, and environment loader
│   ├── models/                    # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── finance.py             # Transactions, Headcount, Budget, Actuals
│   │   ├── alerts.py              # Alert rules, severity, triggered alerts
│   │   └── audit.py               # Audit records and calculation assumptions
│   ├── ingestion/                 # Excel ingestion engine
│   │   ├── __init__.py
│   │   ├── excel_loader.py        # OpenPyXL + Pandas multi-tab parser
│   │   ├── schema_mapper.py       # Heuristic + LLM column alias resolver
│   │   └── validator.py           # Pre-calculation data integrity checks
│   ├── engine/                    # Deterministic finance calculations
│   │   ├── __init__.py
│   │   ├── burn_rate.py           # Gross burn, Net burn, Rolling averages
│   │   ├── runway.py              # Liquid cash, runway months, zero/neg burn handling
│   │   ├── headcount.py           # Loaded cost, department allocation, open roles
│   │   ├── variance.py            # Budget vs Actuals, favorable/unfavorable
│   │   └── sensitivity.py         # Scenario modelling (base, upside, downside)
│   ├── alerts/                    # Rule-based alert evaluator
│   │   ├── __init__.py
│   │   └── rule_evaluator.py      # Threshold evaluation, severity rating
│   ├── llm/                       # Thin cognitive LLM layer
│   │   ├── __init__.py
│   │   ├── claude_runner.py       # `claude -p` execution & mock fallback
│   │   ├── prompt_templates.py    # Grounded prompts with static financial context
│   │   └── narrative.py           # Variance explanation & alert brief synthesis
│   ├── audit/                     # Tamper-evident ledger
│   │   ├── __init__.py
│   │   └── ledger.py              # SHA-256 hash-chained event logger
│   └── reporting/                 # Presentation and exports
│       ├── __init__.py
│       ├── terminal_view.py       # Rich dashboard renderer
│       ├── markdown_export.py     # Jinja2 executive summary
│       └── json_export.py         # Machine-readable report payload
└── tests/
    ├── __init__.py
    ├── conftest.py                # Fixtures and sample Excel builder
    ├── test_ingestion.py          # Multi-tab Excel reading and validation tests
    ├── test_burn_calculations.py  # 100% precision tests for burn & runway
    ├── test_headcount.py          # Headcount cost calculation tests
    ├── test_variance.py           # Budget vs actual variance tests
    ├── test_alerts.py             # Configurable rule alerts tests
    ├── test_llm_layer.py          # Schema mapping & narrative generation tests
    └── test_audit_ledger.py       # Cryptographic hash verification tests
```

---

## 4. Dependencies (`requirements.txt`)

```
pandas>=2.0.0
openpyxl>=3.1.2
pydantic>=2.5.0
typer>=0.9.0
rich>=13.0.0
pyyaml>=6.0.1
jinja2>=3.1.2
pytest>=7.4.0
pytest-cov>=4.1.0
```
