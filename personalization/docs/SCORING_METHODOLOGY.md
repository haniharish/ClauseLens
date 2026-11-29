# Scoring Methodology

## Research Formula

The ClauseLens personalization module implements the **Profile-Conditioned Relevance Score** from our research paper:

```
R(c, u) = S(c) × [λ × max(0, cos(e_c, e_u)) + (1-λ) × L(c, j_u, b_u)]
```

---

## Formula Components

### S(c) – Severity Prior

The severity prior reflects how inherently risky a clause category is, **independent of the user**.

| Clause Category | Severity S(c) |
|-----------------|:---:|
| Arbitration and Jurisdiction | 0.90 |
| Liability Limitation | 0.85 |
| Children and Age | 0.85 |
| Data Sharing with Third Parties | 0.80 |
| Unilateral Change of Terms | 0.75 |
| Auto-renewal and Fees | 0.70 |
| Content License | 0.60 |
| Account Termination | 0.60 |
| Data Retention | 0.55 |
| Data Collection | 0.50 |
| Other | 0.10 |

> **Source:** Research paper Table 1. These are initial illustrative values, not experimentally optimised.

---

### cos(e_c, e_u) – Semantic Similarity

Computed using the Sentence Transformer model `all-MiniLM-L6-v2`:

```
cos(e_c, e_u) = (e_c · e_u) / (‖e_c‖ × ‖e_u‖)
```

- `e_c` = clause embedding (384-dim vector, unit norm)
- `e_u` = user profile embedding (384-dim vector, unit norm)
- Result ∈ [−1, 1]
- **Clipped to 0** in the formula: `max(0, cos(e_c, e_u))`

---

### λ – Mixing Weight

Controls the trade-off between semantic relevance and legal relevance.

- `λ = 1.0`: Only semantic similarity matters.
- `λ = 0.0`: Only legal weight matters.
- `λ = 0.5`: Equal weighting (initial research configuration).

> λ = 0.5 is the **initial illustrative value**. It should be tuned using persona-annotated development data (e.g., by maximising nDCG@k). Keep the final test data separate from the tuning data.

---

### L(c, j_u, b_u) – Legal Weight

Combines jurisdiction-level and age-band weights:

```
L(c, j_u, b_u) = min(1.0, base_weight(j_u, category) × age_multiplier(b_u, category))
```

Where `base_weight` is the jurisdiction-category table and `age_multiplier` amplifies certain categories for specific age groups.

---

## Two Scoring Conditions

**Condition 1 – Legal mapping applies:**
```
R = S × [λ × max(0, cos) + (1-λ) × L]
```

**Condition 2 – No applicable legal mapping:**
```
R = S × max(0, cos)
```

> When the user's jurisdiction is "Other" or no specific mapping exists for a clause category, the formula falls back to Condition 2. This prevents the application of an inappropriate legal weight.

---

## Output Bounds

When all inputs are valid:
- `0 ≤ S ≤ 1`
- `0 ≤ max(0, cos) ≤ 1`
- `0 ≤ L ≤ 1`
- `0 ≤ λ ≤ 1`

Therefore: `0 ≤ R ≤ S ≤ 1`.

The score is bounded above by the severity prior. A clause with low severity can never achieve a high personalised relevance score, even with perfect semantic similarity.

---

## Risk Level Thresholds

| Risk Level | Minimum Score |
|------------|:---:|
| Critical | 0.75 |
| High | 0.55 |
| Medium | 0.35 |
| Low | 0.00 |

---

## Evaluation Metrics

| Metric | Description |
|--------|-------------|
| nDCG@k | Normalised Discounted Cumulative Gain at rank k |
| Precision@k | Fraction of top-k results that are relevant |
| Recall@k | Fraction of relevant items retrieved in top-k |

Graded relevance labels (from research paper):
- `0` = Not relevant
- `1` = Relevant
- `2` = Critical

---

## Limitations

1. The formula assumes a single mixing weight λ for all clause categories. Category-specific λ values could improve performance.
2. Semantic similarity depends entirely on the quality of the Sentence Transformer model and the quality of the user profile text description.
3. Legal weights are static mappings. They do not dynamically interpret clause text under a legal framework.
4. The system does not evaluate whether a clause is legally compliant or non-compliant.
5. Human annotation of persona × clause labels is needed for robust evaluation.
