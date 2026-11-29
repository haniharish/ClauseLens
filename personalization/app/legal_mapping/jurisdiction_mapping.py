"""
app/legal_mapping/jurisdiction_mapping.py

Maps (jurisdiction, clause_category) pairs to legal-relevance weights.

DISCLAIMER
----------
These weights are illustrative starting points derived from the research
paper's methodology.  They do NOT constitute legal advice or a determination
of legal compliance.  The mapping should be reviewed and updated whenever
applicable laws or regulations change.

Legal frameworks referenced:
  India  : Digital Personal Data Protection Act, 2023 (DPDPA) and
            Digital Personal Data Protection Rules, 2025.
  EU     : General Data Protection Regulation (GDPR), 2016/679.
  USA    : Children's Online Privacy Protection Act (COPPA, 1998 / amended 2013).

Weight semantics:
  1.0 = maximum relevance under this jurisdiction for this clause type.
  0.0 = no specific relevance mapping (use formula's no-mapping condition).

All values are configurable via LEGAL_MAPPING.json or the defaults below.
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

# ---------------------------------------------------------------------------
# Jurisdiction × Clause-Category weight table
# ---------------------------------------------------------------------------
# Key   : (jurisdiction, clause_category)
# Value : float in [0, 1]
#
# These are ILLUSTRATIVE weights for the research demonstration.
# They do NOT represent official legal rulings.
# ---------------------------------------------------------------------------

JURISDICTION_WEIGHTS: Dict[Tuple[str, str], float] = {

    # ---- INDIA (DPDPA 2023 / DPDP Rules 2025) ----
    ("India", "Data Collection"):                   0.90,
    ("India", "Data Sharing with Third Parties"):   0.85,
    ("India", "Data Retention"):                    0.80,
    ("India", "Children and Age"):                  0.80,
    ("India", "Arbitration and Jurisdiction"):       0.70,
    ("India", "Liability Limitation"):               0.60,
    ("India", "Account Termination"):               0.55,
    ("India", "Unilateral Change of Terms"):         0.65,
    ("India", "Content License"):                   0.50,
    ("India", "Auto-renewal and Fees"):             0.45,

    # ---- EUROPEAN UNION (GDPR) ----
    ("European Union", "Data Collection"):                   0.95,
    ("European Union", "Data Sharing with Third Parties"):   0.95,
    ("European Union", "Data Retention"):                    0.90,
    ("European Union", "Children and Age"):                  0.85,
    ("European Union", "Arbitration and Jurisdiction"):       0.75,
    ("European Union", "Liability Limitation"):               0.70,
    ("European Union", "Account Termination"):               0.60,
    ("European Union", "Unilateral Change of Terms"):         0.75,
    ("European Union", "Content License"):                   0.60,
    ("European Union", "Auto-renewal and Fees"):             0.55,

    # ---- UNITED STATES (COPPA focus for under-13) ----
    ("United States", "Children and Age"):                  0.95,
    ("United States", "Data Collection"):                   0.70,
    ("United States", "Data Sharing with Third Parties"):   0.65,
    ("United States", "Data Retention"):                    0.55,
    ("United States", "Arbitration and Jurisdiction"):       0.80,
    ("United States", "Liability Limitation"):               0.75,
    ("United States", "Account Termination"):               0.50,
    ("United States", "Unilateral Change of Terms"):         0.60,
    ("United States", "Content License"):                   0.55,
    ("United States", "Auto-renewal and Fees"):             0.50,
}


def get_jurisdiction_weight(
    jurisdiction: str,
    clause_category: str,
) -> Optional[float]:
    """
    Return the legal relevance weight for a (jurisdiction, clause_category) pair.

    Args:
        jurisdiction:    Validated jurisdiction label (e.g. "India").
        clause_category: Clause category name (e.g. "Data Collection").

    Returns:
        Float weight in [0, 1], or None if no mapping exists.
    """
    return JURISDICTION_WEIGHTS.get((jurisdiction, clause_category))


def list_mapped_categories(jurisdiction: str) -> list[str]:
    """Return all clause categories that have a mapping for a jurisdiction."""
    return [cat for (jur, cat) in JURISDICTION_WEIGHTS if jur == jurisdiction]
