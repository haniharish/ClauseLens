"""
app/evaluation/baseline.py

Baseline ranking strategies for comparison against the research formula.

Two baselines:
  1. Severity-only ranking: rank clauses by S(c) alone.
  2. Prompt-only personalization: rank by cosine similarity alone
     (no severity prior, no legal weight).

These baselines are used to demonstrate that the full formula
R(c,u) = S(c) × [λ × max(0,cos) + (1-λ) × L]
outperforms simpler approaches on persona-annotated data.

IMPORTANT: Do not use hardcoded benchmark numbers.
Run evaluation_runner.py with actual annotated data.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from app.scoring.scoring_config import SEVERITY_PRIORS, DEFAULT_SEVERITY


@dataclass
class BaselineInput:
    """Minimal input for baseline ranking."""
    clause_id: int
    category: str
    cosine_similarity: float   # pre-computed cos(e_c, e_u)
    severity: float = None     # resolved below if None

    def __post_init__(self):
        if self.severity is None:
            self.severity = SEVERITY_PRIORS.get(self.category, DEFAULT_SEVERITY)


def severity_only_ranking(clauses: List[BaselineInput]) -> List[BaselineInput]:
    """
    Rank clauses by severity prior S(c) alone.
    This is the simplest possible baseline — no personalisation.
    """
    return sorted(clauses, key=lambda c: (-c.severity, c.clause_id))


def similarity_only_ranking(clauses: List[BaselineInput]) -> List[BaselineInput]:
    """
    Rank clauses by cosine similarity alone.
    Personalised but ignores severity and legal context.
    """
    return sorted(
        clauses,
        key=lambda c: (-max(0.0, c.cosine_similarity), c.clause_id),
    )


def get_severity_only_labels(
    ranked: List[BaselineInput],
    ground_truth: dict[int, int],
) -> List[int]:
    """Map ranked clauses to ground-truth labels (severity-only baseline)."""
    return [ground_truth.get(c.clause_id, 0) for c in ranked]


def get_similarity_only_labels(
    ranked: List[BaselineInput],
    ground_truth: dict[int, int],
) -> List[int]:
    """Map ranked clauses to ground-truth labels (similarity-only baseline)."""
    return [ground_truth.get(c.clause_id, 0) for c in ranked]
