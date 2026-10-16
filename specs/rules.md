# Project Development Rules & Constraints
## Task 11: Burn Rate Monitor — Deterministic Finance Engine with Thin LLM Layer

---

## 1. Cardinal Architectural Constraints

### Rule 1: Zero LLM Math & No Generative Financial Authoritativeness
- Under **NO** circumstances may an LLM model or prompt be invoked to calculate sums, subtractions, variances, percentages, rolling averages, headcount costs, or runway months.
- All financial metrics must be computed strictly in Python using deterministic algorithms and Decimal-safe arithmetic.
- The LLM's role is strictly confined to:
  1. Resolving unfamiliar column names to canonical schema keys.
  2. Synthesizing executive narrative summaries explaining deterministic variance data.
  3. Drafting contextual alert briefs for leadership notifications.
- All numbers cited in generated narratives must match the deterministic calculation output verbatim.

### Rule 2: Absolute Task Isolation
- All code, dependencies, data files, configurations, tests, and documentation for Task 11 must reside strictly within `task-11-burn-rate-monitor/`.
- Never modify, import from, overwrite, or delete files belonging to root (Task 9) or other subdirectories (e.g., `task-10-timecard-curator/`).
- Task 11 must be fully self-contained and run cleanly from a fresh checkout of its own repository.

### Rule 3: Schema Caching & Zero-Token Repeat Ingestion
- Any column mapping determined via heuristic resolution or LLM assistance must be immediately committed to `config/schema_cache.json`.
- Subsequent runs encountering the same column headers must retrieve the cached mapping, consuming zero tokens and executing in sub-second time.

### Rule 4: Division-by-Zero & Boundary Safety
- Financial metrics must handle all edge cases safely:
  - If Net Burn $\le 0$ (profitable or cash flow neutral), runway must return `float('inf')` or formatted string `"Profitable / Self-Sustaining"` rather than raising a division error.
  - If Budget = 0 and Actual > 0, percentage variance must be marked as `Infinite / Unbudgeted Spend` rather than dividing by zero.
  - Missing sheets or empty date columns must fail fast with clear, actionable validation error messages.

### Rule 5: Zero External Server or Database Overhead
- Do not require PostgreSQL, MySQL, Redis, or external cloud services.
- Data storage and state persistence rely entirely on standard local files: `.xlsx`, `.json`, `.yaml`.
- Guarantees instant setup, 100% portability, and clean execution in automated grading environments.

### Rule 6: Offline Testability & Fallback Resilience
- The system must function completely and pass all unit/integration tests even when offline or when `claude` CLI / `CLAUDE_KEY` is unavailable.
- Provide a high-quality deterministic heuristic fallback for column mapping and narrative generation when external LLM execution is skipped or errors.

### Rule 7: Non-Interactive, Idempotent Execution in `run.yaml`
- In accordance with AIntropy grading constraints, all commands defined in `run.yaml` (`setup_commands`, `run_commands`, `test_commands`) must be strictly non-interactive and idempotent.
- CLI must support flags such as `--file`, `--config`, `--non-interactive`, `--export-json`, and `--export-md`.

### Rule 8: Cryptographic Audit Ledger
- Every ingested file, column mapping choice, calculation assumption, calculation result, and alert trigger must be logged to an append-only audit ledger with SHA-256 hash chaining.
- The ledger must verify chain integrity on startup and report any detected tampering.
