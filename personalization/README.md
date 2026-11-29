# ClauseLens – Personalization & Risk Analysis Module

> **Member 5 | ClauseLens University Capstone Project**

---

## What This Module Does

This module implements a **mathematical, semantic, and legal-weight-based clause relevance engine** that ranks legal clauses in Terms & Conditions and Privacy Policy documents according to individual user profiles.

The same document produces **different clause rankings** for different users based on their age group, intended use, and jurisdiction.

---

## Research Formula

```
R(c,u) = S(c) × [λ × max(0, cos(e_c,e_u)) + (1-λ) × L(c,j_u,b_u)]
```

| Symbol | Meaning |
|--------|---------|
| `R(c,u)` | Personalised relevance score of clause `c` for user `u` |
| `S(c)` | Severity prior of the clause category |
| `λ` | Mixing weight between semantic similarity and legal weight |
| `cos(e_c,e_u)` | Cosine similarity between clause and user-profile embeddings |
| `L(c,j_u,b_u)` | Legal weight based on clause category, jurisdiction, and age-band |

**When no legal mapping applies:** `R = S × max(0, cos(e_c,e_u))`

> ⚠️ **Disclaimer:** This module provides informational risk signals. It does NOT constitute legal advice or a legal-compliance determination.

---

## Why Sentence Transformers?

- Encode both clause text and user profile descriptions into the **same semantic vector space**.
- Model used: `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional embeddings).
- Shared with Member 4's NLP module for embedding compatibility.
- Fast, lightweight, and works offline.

---

## Project Structure

```
personalization/
├── app/
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Settings (env-vars)
│   ├── api/
│   │   ├── routes.py              # API endpoint definitions
│   │   └── schemas.py             # Pydantic request/response models
│   ├── profile/
│   │   ├── profile_processor.py   # Profile validation & text encoding
│   │   └── profile_encoder.py     # Sentence Transformer profile embedding
│   ├── embeddings/
│   │   ├── embedding_service.py   # Clause embedding management + caching
│   │   └── similarity.py          # Cosine similarity computation
│   ├── legal_mapping/
│   │   ├── jurisdiction_mapping.py # Jurisdiction weight tables
│   │   ├── age_mapping.py          # Age-band multiplier tables
│   │   └── legal_weights.py        # Combined L(c,j_u,b_u) computation
│   ├── scoring/
│   │   ├── relevance_scorer.py    # Exact research formula implementation
│   │   ├── severity_handler.py    # Severity prior lookup and validation
│   │   └── scoring_config.py      # Configurable scoring parameters
│   ├── ranking/
│   │   └── clause_ranker.py       # Sort and filter ranked clauses
│   ├── explanations/
│   │   └── personalized_explainer.py  # Natural-language explanations
│   ├── evaluation/
│   │   ├── metrics.py             # nDCG@k, Precision@k, Recall@k
│   │   ├── baseline.py            # Severity-only and similarity-only baselines
│   │   └── evaluation_runner.py   # Full evaluation pipeline
│   ├── services/
│   │   └── personalization_service.py  # Complete pipeline orchestration
│   └── utils/
│       ├── validators.py          # Input validation helpers
│       └── logger.py              # Loguru logger configuration
├── data/
│   ├── sample_profiles.json
│   ├── sample_clauses.json
│   └── legal_mapping.json
├── tests/                         # Pytest test suite
├── docs/                          # Architecture and API documentation
├── demo_personas.py               # Three-persona demonstration script
└── requirements.txt
```

---

## Quick Start

### 1. Install dependencies

```bash
cd personalization
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env as needed
```

### 3. Start the FastAPI server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

Open Swagger UI: http://localhost:8002/docs

### 4. Run the three-persona demonstration

```bash
python demo_personas.py
```

### 5. Run all tests

```bash
pytest tests/ -v
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/personalization/health/` | Service health check |
| `POST` | `/api/personalization/profile/` | Validate a user profile |
| `POST` | `/api/personalization/analyze/` | Full personalized analysis |
| `POST` | `/api/personalization/score/` | Score a single clause |
| `POST` | `/api/personalization/rank/` | Ranked clauses with filters |
| `POST` | `/api/personalization/explain/` | Natural-language explanations |
| `POST` | `/api/personalization/compare/` | Multi-profile comparison |

---

## Integration

| Team Member | Integration |
|-------------|------------|
| Member 2 (Django) | Calls `/api/personalization/analyze/` with profiles and clauses |
| Member 3 (Database) | Stores `relevance_score`, `risk_level`, `rank`, `why_it_matters` |
| Member 4 (NLP) | Provides `clause_id`, `category`, `embedding` (all-MiniLM-L6-v2) |
| Member 6 (Alerts) | Calls `/api/personalization/score/` for `R(c',u)` in alert formula |

---

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Sentence Transformer model |
| `DEFAULT_LAMBDA` | `0.5` | Mixing weight λ |
| `TOP_K` | `5` | Default ranking cutoff |
| `API_PORT` | `8002` | Service port |

---

## Legal Notice

> Legal weights are **illustrative starting points** derived from the research paper methodology.
> They reference the DPDPA 2023, GDPR, and COPPA frameworks.
> **They do not constitute legal advice, compliance judgments, or official interpretations of these laws.**
> Review and update the mappings whenever applicable laws or regulations change.
