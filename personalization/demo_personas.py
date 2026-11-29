"""
demo_personas.py

Three-persona demonstration for ClauseLens Personalization Module.

PERSONAS:
  A – College student in India (age 18-64, Student + Personal, India)
  B – Parent of minor in USA  (age 18-64, Parent of Minor, United States)
  C – Freelancer in EU        (age 18-64, Freelancer, European Union)

DOCUMENT:
  Shared fictional Privacy Policy with 7 clause categories.

DISCLAIMER:
  All data, embeddings, and scores in this demonstration are ILLUSTRATIVE.
  Actual scores depend on real Sentence Transformer embeddings.
  This script is NOT a legal analysis or compliance determination.

Usage:
  cd personalization
  python demo_personas.py
"""

from __future__ import annotations

import json
from app.services.personalization_service import ClauseInput, run_personalization

# ---------------------------------------------------------------------------
# Shared clause set (fictional Privacy Policy)
# ---------------------------------------------------------------------------
CLAUSES = [
    ClauseInput(
        clause_id=101,
        category="Data Collection",
        original_text=(
            "We collect personal information including your name, email address, "
            "browsing history, device identifiers, and location data when you use our services."
        ),
        summary="Collects extensive personal data including identifiers and location.",
    ),
    ClauseInput(
        clause_id=102,
        category="Data Sharing with Third Parties",
        original_text=(
            "The company may share personal information with third-party advertising partners, "
            "analytics providers, and business affiliates for marketing and service improvement."
        ),
        summary="Data shared with advertisers and analytics companies.",
    ),
    ClauseInput(
        clause_id=103,
        category="Children and Age",
        original_text=(
            "Our service may collect personal information from users who are children under 13. "
            "Parents or guardians must provide verifiable consent before a child may use the service."
        ),
        summary="Collects children's data with parental consent requirement.",
    ),
    ClauseInput(
        clause_id=104,
        category="Arbitration and Jurisdiction",
        original_text=(
            "Any disputes arising from these Terms shall be resolved through binding arbitration "
            "under the rules of the American Arbitration Association, seated in Delaware, USA."
        ),
        summary="Disputes resolved by binding US arbitration; waives class action rights.",
    ),
    ClauseInput(
        clause_id=105,
        category="Data Retention",
        original_text=(
            "We retain your personal data for as long as your account is active and "
            "for a period of five years thereafter, or as required by applicable law."
        ),
        summary="Data retained for account lifetime plus 5 years.",
    ),
    ClauseInput(
        clause_id=106,
        category="Auto-renewal and Fees",
        original_text=(
            "Your subscription will automatically renew at the end of each billing cycle. "
            "You authorise us to charge your payment method on file without further notice."
        ),
        summary="Subscription auto-renews; cancellation required to stop billing.",
    ),
    ClauseInput(
        clause_id=107,
        category="Account Termination",
        original_text=(
            "We reserve the right to suspend or permanently terminate your account at our "
            "sole discretion, with or without notice, for any violation of these Terms."
        ),
        summary="Account can be terminated at any time without notice.",
    ),
]

# ---------------------------------------------------------------------------
# Personas
# ---------------------------------------------------------------------------
PERSONAS = [
    {
        "name": "Persona A – Student in India",
        "profile": {
            "user_id": 1,
            "age_group": "18-64",
            "intended_use": ["Student", "Personal"],
            "jurisdiction": "India",
        },
    },
    {
        "name": "Persona B – Parent in USA",
        "profile": {
            "user_id": 2,
            "age_group": "18-64",
            "intended_use": ["Parent of Minor"],
            "jurisdiction": "United States",
        },
    },
    {
        "name": "Persona C – Freelancer in EU",
        "profile": {
            "user_id": 3,
            "age_group": "18-64",
            "intended_use": ["Freelancer"],
            "jurisdiction": "European Union",
        },
    },
]


def run_demo() -> None:
    print("=" * 70)
    print("CLAUSELENS PERSONALIZATION DEMO – THREE PERSONAS")
    print("DISCLAIMER: All scores are computed from actual Sentence Transformer")
    print("embeddings. Numerical results will vary. This is NOT legal advice.")
    print("=" * 70)

    for persona in PERSONAS:
        print(f"\n{'─' * 60}")
        print(f"  {persona['name']}")
        print(f"{'─' * 60}")

        result = run_personalization(
            raw_profile=persona["profile"],
            document_id=999,
            clauses=CLAUSES,
            lambda_=0.5,
            top_k=None,
        )

        if not result.success:
            print(f"  ERROR: {result.error}")
            continue

        print(f"  {'Rank':<5} {'Clause ID':<10} {'Category':<35} "
              f"{'Severity':<10} {'Sim':<8} {'LegalW':<8} {'Score':<8} {'Risk'}")
        print(f"  {'-'*5} {'-'*10} {'-'*35} {'-'*10} {'-'*8} {'-'*8} {'-'*8} {'-'*8}")

        for r in result.ranking:
            lw_str = f"{r['legal_weight']:.3f}" if r['legal_weight'] is not None else "N/A"
            print(
                f"  {r['rank']:<5} {r['clause_id']:<10} {r['category']:<35} "
                f"{r['severity']:<10.3f} {r['semantic_similarity']:<8.4f} "
                f"{lw_str:<8} {r['relevance_score']:<8.4f} {r['risk_level']}"
            )

        print(f"\n  Top explanation ({result.ranking[0]['category']}):")
        print(f"  → {result.ranking[0]['why_it_matters'][:200]}...")

    print("\n" + "=" * 70)
    print("Demo complete. See output above for per-persona clause rankings.")
    print("=" * 70)


if __name__ == "__main__":
    run_demo()
