"""
app/evaluation/evaluation_runner.py

Runs the full evaluation comparing the research formula against baselines.

Outputs a report with per-persona nDCG@k, Precision@k, and Recall@k.

IMPORTANT:
  All annotation data used here is ILLUSTRATIVE / SAMPLE DATA.
  Real evaluation should use human-annotated persona × clause labels.
  Keep final test data separate from any parameter-tuning data.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict, List, Optional

from app.evaluation.baseline import BaselineInput, severity_only_ranking, similarity_only_ranking
from app.evaluation.metrics import evaluate_ranking
from app.services.personalization_service import ClauseInput, run_personalization
from app.utils.logger import logger


@dataclass
class EvaluationSet:
    """
    One evaluation instance: a persona, a set of clauses with ground-truth labels.

    ground_truth maps clause_id → relevance label (0=Not relevant, 1=Relevant, 2=Critical).

    DISCLAIMER: These labels are illustrative sample annotations.
    """
    persona_name: str
    raw_profile: dict
    clauses: List[ClauseInput]
    ground_truth: Dict[int, int]


def run_evaluation(
    eval_sets: List[EvaluationSet],
    k_values: List[int] = None,
    lambda_: float = 0.5,
) -> dict:
    """
    Evaluate the research formula and both baselines across all persona sets.

    Args:
        eval_sets: List of EvaluationSet objects with ground-truth labels.
        k_values:  List of k cut-offs (default [3, 5]).
        lambda_:   Mixing weight for the research formula.

    Returns:
        Nested dict: { persona → { method → { metric → score } } }
    """
    if k_values is None:
        k_values = [3, 5]

    all_results: dict = {}

    for es in eval_sets:
        logger.info(f"Evaluating persona: {es.persona_name}")

        # ----- Research formula ranking ------------------------------------
        result = run_personalization(
            raw_profile=es.raw_profile,
            document_id=0,
            clauses=es.clauses,
            lambda_=lambda_,
            top_k=None,
        )

        if not result.success:
            logger.error(f"Personalization failed for {es.persona_name}: {result.error}")
            continue

        research_ranked_ids = [r["clause_id"] for r in result.ranking]
        research_labels = [es.ground_truth.get(cid, 0) for cid in research_ranked_ids]

        # ----- Severity-only baseline --------------------------------------
        baseline_inputs = [
            BaselineInput(
                clause_id=c.clause_id,
                category=c.category,
                cosine_similarity=0.0,  # not used for severity-only
            )
            for c in es.clauses
        ]
        sev_ranked = severity_only_ranking(baseline_inputs)
        sev_labels = [es.ground_truth.get(c.clause_id, 0) for c in sev_ranked]

        # ----- Similarity-only baseline ------------------------------------
        # We need cosine similarities — reuse from research result
        sim_map = {r["clause_id"]: r["semantic_similarity"] for r in result.ranking}
        sim_inputs = [
            BaselineInput(
                clause_id=c.clause_id,
                category=c.category,
                cosine_similarity=sim_map.get(c.clause_id, 0.0),
            )
            for c in es.clauses
        ]
        sim_ranked = similarity_only_ranking(sim_inputs)
        sim_labels = [es.ground_truth.get(c.clause_id, 0) for c in sim_ranked]

        all_ground_truth = list(es.ground_truth.values())

        persona_results: dict = {}
        for k in k_values:
            persona_results[f"k={k}"] = {
                "research_formula": evaluate_ranking(research_labels, all_ground_truth, k),
                "severity_only_baseline": evaluate_ranking(sev_labels, all_ground_truth, k),
                "similarity_only_baseline": evaluate_ranking(sim_labels, all_ground_truth, k),
            }

        all_results[es.persona_name] = persona_results

    return all_results


def print_evaluation_report(results: dict) -> None:
    """Print a formatted evaluation report to stdout."""
    print("\n" + "=" * 70)
    print("CLAUSELENS PERSONALIZATION EVALUATION REPORT")
    print("NOTE: All annotation data is ILLUSTRATIVE SAMPLE DATA.")
    print("=" * 70)

    for persona, k_results in results.items():
        print(f"\nPersona: {persona}")
        print("-" * 50)
        for k_label, methods in k_results.items():
            print(f"  {k_label}:")
            for method, metrics in methods.items():
                metrics_str = "  ".join(f"{m}: {v}" for m, v in metrics.items())
                print(f"    [{method}]  {metrics_str}")

    print("\n" + "=" * 70)
