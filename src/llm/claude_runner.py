"""Thin LLM Runner invoking `claude -p` with environment key and fallback support."""

import json
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional


class ClaudeRunner:
    """Manages invocations to Claude CLI (`claude -p`) using CLAUDE_KEY."""

    def __init__(self, timeout_seconds: int = 15):
        self.timeout = timeout_seconds
        self.claude_bin = shutil.which("claude")
        self.claude_key = os.getenv("CLAUDE_KEY", "")

    @property
    def is_available(self) -> bool:
        """True if `claude` executable exists and CLAUDE_KEY is configured."""
        return bool(self.claude_bin and self.claude_key)

    def run_prompt(self, prompt: str) -> Optional[str]:
        """Execute `claude -p` synchronously with timeout."""
        if not self.is_available:
            return None

        try:
            env = os.environ.copy()
            # Run `claude -p` passing prompt
            res = subprocess.run(
                [self.claude_bin, "-p", prompt],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                env=env,
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout.strip()
            return None
        except Exception:
            return None

    def map_columns_prompt(
        self,
        sheet_type: str,
        unmapped_cols: List[str],
        canonical_targets: List[str],
    ) -> Dict[str, str]:
        """Ask Claude to map unknown column headers to canonical keys."""
        if not self.is_available:
            return {}

        prompt = (
            f"You are a strict data ingestion assistant. Map these raw column headers for an "
            f"Excel '{sheet_type}' sheet to the closest canonical key.\n"
            f"Raw Columns: {unmapped_cols}\n"
            f"Allowed Canonical Keys: {canonical_targets}\n\n"
            f"Respond ONLY with a valid JSON object mapping each raw column to one allowed canonical key, "
            f"or null if no plausible match exists. Example: {{\"T&E\": \"amount\"}}"
        )

        output = self.run_prompt(prompt)
        if not output:
            return {}

        try:
            # Extract JSON block
            cleaned = output
            if "```json" in cleaned:
                cleaned = cleaned.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned:
                cleaned = cleaned.split("```")[1].split("```")[0].strip()
            res = json.loads(cleaned)
            return {k: v for k, v in res.items() if v in canonical_targets}
        except Exception:
            return {}
