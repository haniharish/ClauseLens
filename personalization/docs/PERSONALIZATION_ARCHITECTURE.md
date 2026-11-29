# Personalization Architecture

## Overview

The ClauseLens Personalization Module is a **standalone FastAPI microservice** that sits between the Django backend (Member 2) and the NLP processing module (Member 4).

It implements a three-stage pipeline:
1. **Profile Encoding** – Convert user profile to a semantic embedding.
2. **Relevance Scoring** – Apply the research formula to each clause.
3. **Ranking & Explanation** – Sort clauses and generate natural-language explanations.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Django Backend (Member 2)                   │
│   POST /api/personalization/analyze/                            │
│   { user_profile, document_id, clauses[{embedding,...}] }       │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              ClauseLens Personalization Service                  │
│                                                                 │
│  ┌────────────────┐    ┌─────────────────────────────────────┐  │
│  │ Profile        │    │ Embedding Service                    │  │
│  │ Processor      │    │  - Precomputed (Member 4)            │  │
│  │  - Validate    │    │  - On-the-fly (SentenceTransformer)  │  │
│  │  - Build text  │    │  - Clause cache (by clause_id)       │  │
│  │  - Encode →    │    └─────────────────────────────────────┘  │
│  │  Profile emb.  │                                             │
│  └───────┬────────┘    ┌─────────────────────────────────────┐  │
│          │             │ Similarity Engine                    │  │
│          └────────────►│  cos(e_c, e_u)                       │  │
│                        │  max(0, cosine) clip                 │  │
│                        └─────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                 Relevance Scorer                         │    │
│  │                                                         │    │
│  │  R(c,u) = S(c) × [λ·max(0,cos) + (1-λ)·L(c,j_u,b_u)]  │    │
│  │                                                         │    │
│  │  ┌─────────────┐  ┌──────────────────────────────────┐  │    │
│  │  │ Severity    │  │ Legal Weight                     │  │    │
│  │  │ Handler     │  │  Jurisdiction × Category table   │  │    │
│  │  │ S(c)        │  │  × Age-band multiplier           │  │    │
│  │  │ from table  │  │  = L(c, j_u, b_u) ∈ [0,1]       │  │    │
│  │  └─────────────┘  └──────────────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  ┌────────────────────┐    ┌────────────────────────────────┐   │
│  │ Clause Ranker      │    │ Personalized Explainer         │   │
│  │  - Sort descending │    │  - Template-based              │   │
│  │  - top-k filter    │    │  - Profile-aware               │   │
│  │  - category filter │    │  - Jurisdiction context        │   │
│  └────────────────────┘    └────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
              { ranking, explanations, scores }
                              │
        ┌─────────────────────┼──────────────────────┐
        ▼                     ▼                      ▼
 Django Backend        PostgreSQL DB          Member 6 Alerts
 (Member 2)           (Member 3)             R(c',u) for
                       store scores           alert formula
```

---

## Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| Profile Processor | `app/profile/profile_processor.py` | Validate and normalise profile |
| Profile Encoder | `app/profile/profile_encoder.py` | Embed profile text |
| Embedding Service | `app/embeddings/embedding_service.py` | Manage clause embeddings |
| Similarity Engine | `app/embeddings/similarity.py` | Cosine similarity |
| Jurisdiction Map | `app/legal_mapping/jurisdiction_mapping.py` | Legal weight lookup |
| Age Map | `app/legal_mapping/age_mapping.py` | Age multiplier lookup |
| Legal Weights | `app/legal_mapping/legal_weights.py` | Combine L(c,j,b) |
| Relevance Scorer | `app/scoring/relevance_scorer.py` | Research formula |
| Severity Handler | `app/scoring/severity_handler.py` | S(c) lookup |
| Clause Ranker | `app/ranking/clause_ranker.py` | Sort and filter |
| Explainer | `app/explanations/personalized_explainer.py` | Explanations |
| Service | `app/services/personalization_service.py` | Full pipeline |
| API Routes | `app/api/routes.py` | FastAPI endpoints |

---

## Data Flow

```
User Profile (JSON)
       │
       ▼
   process_profile()     → validated ProcessedProfile
       │
       ▼
   encode_profile()      → profile_embedding (384-dim numpy array)
       │
       └──────────────── for each clause:
                             │
                             ├── get_clause_embedding()   → clause_embedding
                             ├── cosine_similarity()      → sim ∈ [-1, 1]
                             ├── get_severity()           → S(c) ∈ [0, 1]
                             ├── compute_legal_weight()   → L or None
                             └── compute_relevance()      → R(c,u) ∈ [0, 1]
                             │
                             ▼
                         rank_clauses()     → sorted RankedClause list
                             │
                             ▼
                         generate_explanation() → why_it_matters string
```

---

## Security Design

- No personal data stored beyond the request lifecycle.
- No cross-user profile leakage (profiles not cached globally).
- Clause embeddings cached by `clause_id` (not by user).
- All inputs validated with Pydantic before processing.
- Environment variables for all configurable values.
- Legal mapping data kept separate from scoring logic.
