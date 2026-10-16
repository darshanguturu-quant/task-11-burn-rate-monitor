"""Cognitive LLM layer package for Burn Rate Monitor."""

from src.llm.claude_runner import ClaudeRunner
from src.llm.narrative import NarrativeSynthesizer
from src.llm.prompt_templates import build_alert_brief_prompt, build_variance_narrative_prompt

__all__ = [
    "ClaudeRunner",
    "NarrativeSynthesizer",
    "build_alert_brief_prompt",
    "build_variance_narrative_prompt",
]
