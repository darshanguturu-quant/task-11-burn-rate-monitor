"""Intelligent column schema mapping with 3-tier resolution:
1. Cache lookup
2. Fuzzy heuristic matching
3. Thin LLM assistance (with automatic cache persistence)
"""

import difflib
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from src.config import DEFAULT_SCHEMA_CACHE_PATH, load_schema_cache, save_schema_cache


def clean_column_name(col: Any) -> str:
    """Normalize a raw column header to lowercase alphanumeric snake_case."""
    if col is None:
        return ""
    text = str(col).strip().lower()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", "_", text)
    return text


class SchemaMapper:
    """Resolves arbitrary Excel column names to canonical schema keys."""

    def __init__(self, cache_path: Path = DEFAULT_SCHEMA_CACHE_PATH):
        self.cache_path = cache_path
        self.cache: Dict[str, Dict[str, List[str]]] = load_schema_cache(cache_path)

    def map_columns(
        self,
        sheet_type: str,
        raw_columns: List[str],
        llm_runner: Optional[Any] = None,
    ) -> Dict[str, str]:
        """
        Map a list of raw column headers to canonical keys.
        Returns a mapping of {original_raw_col: canonical_key}.
        """
        mapping: Dict[str, str] = {}
        sheet_cache = self.cache.get(sheet_type, {})
        unmapped_cols: List[str] = []
        updated_cache = False

        for col in raw_columns:
            cleaned = clean_column_name(col)
            if not cleaned:
                continue

            # 1. Direct cache check
            canonical = self._lookup_cache(sheet_cache, cleaned)
            if canonical:
                mapping[col] = canonical
                continue

            # 2. Fuzzy heuristic match
            canonical_fuzzy = self._fuzzy_match(sheet_cache, cleaned)
            if canonical_fuzzy:
                mapping[col] = canonical_fuzzy
                # Register in cache
                if canonical_fuzzy not in sheet_cache:
                    sheet_cache[canonical_fuzzy] = []
                if cleaned not in sheet_cache[canonical_fuzzy]:
                    sheet_cache[canonical_fuzzy].append(cleaned)
                    updated_cache = True
                continue

            unmapped_cols.append(col)

        # 3. Thin LLM resolution for remaining unknown columns if runner provided
        if unmapped_cols and llm_runner is not None:
            llm_results = self._resolve_via_llm(sheet_type, unmapped_cols, llm_runner)
            for raw_col, canonical in llm_results.items():
                mapping[raw_col] = canonical
                if canonical not in sheet_cache:
                    sheet_cache[canonical] = []
                cleaned = clean_column_name(raw_col)
                if cleaned and cleaned not in sheet_cache[canonical]:
                    sheet_cache[canonical].append(cleaned)
                    updated_cache = True

        if updated_cache:
            self.cache[sheet_type] = sheet_cache
            save_schema_cache(self.cache, self.cache_path)

        return mapping

    def _lookup_cache(self, sheet_cache: Dict[str, List[str]], cleaned_name: str) -> Optional[str]:
        for canonical, aliases in sheet_cache.items():
            if cleaned_name == canonical or cleaned_name in aliases:
                return canonical
        return None

    def _fuzzy_match(self, sheet_cache: Dict[str, List[str]], cleaned_name: str) -> Optional[str]:
        all_candidates: Dict[str, str] = {}
        for canonical, aliases in sheet_cache.items():
            all_candidates[canonical] = canonical
            for alias in aliases:
                all_candidates[alias] = canonical

        matches = difflib.get_close_matches(cleaned_name, all_candidates.keys(), n=1, cutoff=0.75)
        if matches:
            return all_candidates[matches[0]]
        return None

    def _resolve_via_llm(
        self,
        sheet_type: str,
        unmapped_cols: List[str],
        llm_runner: Any,
    ) -> Dict[str, str]:
        canonical_targets = list(self.cache.get(sheet_type, {}).keys())
        if not canonical_targets or not hasattr(llm_runner, "map_columns_prompt"):
            return {}
        try:
            return llm_runner.map_columns_prompt(sheet_type, unmapped_cols, canonical_targets)
        except Exception:
            return {}
