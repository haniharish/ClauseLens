"""
app/scoring/scoring_config.py

Configurable scoring parameters for the ClauseLens personalization module.

These are INITIAL ILLUSTRATIVE values as described in the research paper.
They are NOT experimentally optimised values.

Tuning guidance:
  - λ (lambda) controls the trade-off between semantic similarity and legal weight.
    It can be tuned using persona-annotated development data (e.g., optimising nDCG@k).
  - Severity priors should match the research paper's initial category table.
  - Weights should be reviewed whenever underlying legal frameworks change.
"""

from __future__ import annotations

from app.config import get_settings

settings = get_settings()

# ---------------------------------------------------------------------------
# Mixing weight λ
# ---------------------------------------------------------------------------
# Controls the balance between:
#   - Semantic similarity: how semantically related the clause is to the user profile.
#   - Legal weight:        how legally relevant the clause category is for the
#                          user's jurisdiction and age group.
#
# Initial value from research paper: 0.5 (equal weighting).
# Override via environment variable DEFAULT_LAMBDA.
# ---------------------------------------------------------------------------
DEFAULT_LAMBDA: float = float(settings.default_lambda)

# ---------------------------------------------------------------------------
# Severity priors S(c)
# Initial category values from the research paper (Table 1).
# ---------------------------------------------------------------------------
SEVERITY_PRIORS: dict[str, float] = {
    "Arbitration and Jurisdiction":     0.90,
    "Liability Limitation":              0.85,
    "Children and Age":                  0.85,
    "Data Sharing with Third Parties":   0.80,
    "Unilateral Change of Terms":        0.75,
    "Auto-renewal and Fees":             0.70,
    "Content License":                   0.60,
    "Account Termination":               0.60,
    "Data Retention":                    0.55,
    "Data Collection":                   0.50,
    "Other":                             0.10,
}

# Default severity for unknown / unmapped categories
DEFAULT_SEVERITY: float = 0.10

# ---------------------------------------------------------------------------
# Risk-level thresholds
# ---------------------------------------------------------------------------
RISK_THRESHOLDS: dict[str, float] = {
    "Critical": 0.75,
    "High":     0.55,
    "Medium":   0.35,
    "Low":      0.0,
}


def get_risk_level(relevance_score: float) -> str:
    """Map a relevance score to a human-readable risk level."""
    for label, threshold in RISK_THRESHOLDS.items():
        if relevance_score >= threshold:
            return label
    return "Low"
