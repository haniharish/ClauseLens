"""
app/evaluation/metrics.py

Evaluation metrics for personalised clause ranking.

Implements:
  - nDCG@k  (Normalised Discounted Cumulative Gain)
  - Precision@k
  - Recall@k

Graded relevance scale (from research paper):
  0 = Not relevant
  1 = Relevant
  2 = Critical

Usage:
  These metrics compare a system-generated ranking against
  persona-annotated ground-truth relevance labels.

IMPORTANT:
  All example/benchmark data used in this module is for
  DEMONSTRATION ONLY and is clearly labelled as illustrative.
"""

from __future__ import annotations

import math
from typing import List


def dcg_at_k(relevance_scores: List[int], k: int) -> float:
    """
    Compute Discounted Cumulative Gain at rank k.

    Args:
        relevance_scores: Ordered list of relevance labels (0, 1, or 2)
                          for the system-ranked documents.
        k: Cut-off rank.

    Returns:
        DCG@k score.
    """
    dcg = 0.0
    for i, rel in enumerate(relevance_scores[:k], start=1):
        dcg += (2 ** rel - 1) / math.log2(i + 1)
    return dcg


def ideal_dcg_at_k(relevance_scores: List[int], k: int) -> float:
    """
    Compute Ideal DCG@k (the best achievable DCG with perfect ranking).

    Args:
        relevance_scores: All available relevance labels (unsorted).
        k: Cut-off rank.

    Returns:
        IDCG@k score.
    """
    ideal = sorted(relevance_scores, reverse=True)
    return dcg_at_k(ideal, k)


def ndcg_at_k(
    system_ranking: List[int],
    all_labels: List[int],
    k: int,
) -> float:
    """
    Compute nDCG@k.

    Args:
        system_ranking: Relevance labels of system-ranked clauses (in rank order).
        all_labels:     All available relevance labels (for computing IDCG).
        k:              Cut-off rank.

    Returns:
        nDCG@k ∈ [0, 1].  Returns 0.0 if IDCG is 0.
    """
    idcg = ideal_dcg_at_k(all_labels, k)
    if idcg == 0.0:
        return 0.0
    return dcg_at_k(system_ranking, k) / idcg


def precision_at_k(system_ranking: List[int], k: int, threshold: int = 1) -> float:
    """
    Compute Precision@k.

    Args:
        system_ranking: Relevance labels of system-ranked clauses (in rank order).
        k:              Cut-off rank.
        threshold:      Minimum relevance label to count as "relevant" (default 1).

    Returns:
        Precision@k ∈ [0, 1].
    """
    top_k = system_ranking[:k]
    if not top_k:
        return 0.0
    relevant = sum(1 for r in top_k if r >= threshold)
    return relevant / len(top_k)


def recall_at_k(
    system_ranking: List[int],
    all_labels: List[int],
    k: int,
    threshold: int = 1,
) -> float:
    """
    Compute Recall@k.

    Args:
        system_ranking: Relevance labels of system-ranked clauses (in rank order).
        all_labels:     All available relevance labels.
        k:              Cut-off rank.
        threshold:      Minimum relevance label to count as "relevant".

    Returns:
        Recall@k ∈ [0, 1].  Returns 0.0 if no relevant items exist.
    """
    total_relevant = sum(1 for r in all_labels if r >= threshold)
    if total_relevant == 0:
        return 0.0
    top_k = system_ranking[:k]
    retrieved_relevant = sum(1 for r in top_k if r >= threshold)
    return retrieved_relevant / total_relevant


def evaluate_ranking(
    system_ranking: List[int],
    all_labels: List[int],
    k: int,
) -> dict:
    """
    Compute nDCG@k, Precision@k, and Recall@k in one call.

    Args:
        system_ranking: Relevance labels ordered by system rank.
        all_labels:     All available relevance labels (for IDCG and Recall).
        k:              Cut-off rank.

    Returns:
        Dict with nDCG@k, Precision@k, Recall@k.
    """
    return {
        f"nDCG@{k}": round(ndcg_at_k(system_ranking, all_labels, k), 4),
        f"Precision@{k}": round(precision_at_k(system_ranking, k), 4),
        f"Recall@{k}": round(recall_at_k(system_ranking, all_labels, k), 4),
    }
