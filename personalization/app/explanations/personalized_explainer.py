"""
app/explanations/personalized_explainer.py

Generates natural-language explanations for why a clause is relevant
to a specific user profile.

Design principles:
  - Template-based explanations (reliable, consistent, no external API needed).
  - Uses actual profile details (age group, intended use, jurisdiction).
  - Refers to clause category and risk level.
  - Avoids unsupported legal conclusions or legal advice.
  - Clearly distinguishes relevance from legal compliance.
  - LLM integration can be added later to improve phrasing.
"""

from __future__ import annotations

from typing import List, Optional

from app.ranking.clause_ranker import RankedClause
from app.profile.profile_processor import ProcessedProfile
from app.utils.logger import logger


# ---------------------------------------------------------------------------
# Template library keyed by (category, [optional context hints])
# ---------------------------------------------------------------------------

CATEGORY_TEMPLATES: dict[str, str] = {
    "Data Collection": (
        "This clause describes what personal information the service collects. "
        "As a user in {jurisdiction}, this may be relevant to you because data "
        "collection practices directly affect your privacy."
    ),
    "Data Sharing with Third Parties": (
        "This clause explains how your personal information may be shared with "
        "external organisations or advertising partners. Given that you use the "
        "platform for {use_str}, this is worth reviewing carefully."
    ),
    "Data Retention": (
        "This clause specifies how long the service retains your personal data. "
        "Users in {jurisdiction} may have specific rights regarding data deletion "
        "that are worth understanding."
    ),
    "Children and Age": (
        "This clause relates to the collection or processing of data belonging to "
        "minors. {children_note} This clause may carry heightened importance "
        "given your profile."
    ),
    "Arbitration and Jurisdiction": (
        "This clause determines how disputes are resolved and which legal system "
        "applies. As a user in {jurisdiction}, this affects your ability to seek "
        "legal remedies in your local courts."
    ),
    "Liability Limitation": (
        "This clause limits the legal responsibility of the service provider. "
        "Understanding these limits may matter to you if you use the platform "
        "for {use_str}."
    ),
    "Account Termination": (
        "This clause describes the conditions under which your account may be "
        "suspended or terminated. This is worth reviewing regardless of your "
        "intended use."
    ),
    "Unilateral Change of Terms": (
        "This clause allows the service to modify its terms without your explicit "
        "consent. As someone using the platform for {use_str}, staying informed "
        "about term changes may be important."
    ),
    "Content License": (
        "This clause grants the service certain rights over content you create "
        "or share. This may be especially relevant if you use the platform for "
        "{use_str}."
    ),
    "Auto-renewal and Fees": (
        "This clause describes automatic payment renewals and fee structures. "
        "If you have subscribed to a paid plan, these terms directly affect "
        "your financial commitments."
    ),
    "Other": (
        "This clause has been identified as potentially relevant based on your "
        "profile characteristics. We recommend reviewing it carefully."
    ),
}

DEFAULT_TEMPLATE = (
    "This clause has been flagged as potentially relevant to your profile. "
    "We recommend reading it carefully in the context of your use of the platform."
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_explanation(
    clause: RankedClause,
    profile: ProcessedProfile,
) -> str:
    """
    Generate a natural-language explanation for why a ranked clause
    matters to a specific user.

    Args:
        clause:  RankedClause with scoring metadata.
        profile: ProcessedProfile with user context.

    Returns:
        Human-readable explanation string.

    DISCLAIMER: This explanation is informational only. It is not legal advice.
    """
    template = CATEGORY_TEMPLATES.get(clause.category, DEFAULT_TEMPLATE)

    use_str = _use_description(profile.intended_use)

    children_note = _children_note(profile.intended_use, profile.age_group)

    explanation = template.format(
        jurisdiction=profile.jurisdiction,
        use_str=use_str,
        children_note=children_note,
    )

    # Append risk-level context
    risk_note = _risk_note(clause.risk_level, clause.relevance_score)
    full_explanation = f"{explanation} {risk_note}"

    # Append legal disclaimer
    full_explanation += (
        " (This is an informational risk signal based on your profile; "
        "it is not a legal opinion or compliance determination.)"
    )

    logger.debug(
        f"Explanation generated for clause_id={clause.clause_id}, "
        f"risk={clause.risk_level}"
    )
    return full_explanation.strip()


def generate_bulk_explanations(
    clauses: List[RankedClause],
    profile: ProcessedProfile,
) -> dict[int, str]:
    """
    Generate explanations for a list of ranked clauses.

    Returns:
        Dict mapping clause_id → explanation string.
    """
    return {c.clause_id: generate_explanation(c, profile) for c in clauses}


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _use_description(intended_use: List[str]) -> str:
    """Format intended use into a readable phrase."""
    use_map = {
        "Personal": "personal purposes",
        "Student": "educational and academic purposes",
        "Freelancer": "freelance and professional work",
        "Business": "business activities",
        "Parent of Minor": "parenting and protecting a minor child",
    }
    parts = [use_map.get(u, u.lower()) for u in intended_use]
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    return ", ".join(parts[:-1]) + f", and {parts[-1]}"


def _children_note(intended_use: List[str], age_group: str) -> str:
    """Generate a context note about children-related relevance."""
    if "Parent of Minor" in intended_use:
        return "Because you are a parent of a minor, this clause is especially important for protecting your child's privacy."
    if age_group in ("under_13", "13-17"):
        return "Because you are a younger user, this clause is especially relevant to your situation."
    return ""


def _risk_note(risk_level: str, score: float) -> str:
    """Add a brief risk-level annotation."""
    return (
        f"Our system rates this clause as {risk_level.upper()} relevance "
        f"for your profile (score: {score:.2f})."
    )
