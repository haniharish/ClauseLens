# API Contract

## ClauseLens Personalization Service — API v1.0

**Base URL:** `http://localhost:8002`
**Django Integration Port:** `8002` (configurable via `API_PORT`)
**Swagger UI:** `http://localhost:8002/docs`

---

## Endpoints

### GET /api/personalization/health/

**Response:**
```json
{
  "status": "ok",
  "service": "ClauseLens Personalization Module",
  "version": "1.0.0",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
}
```

---

### POST /api/personalization/analyze/

**Purpose:** Full personalized analysis — the main endpoint called by Member 2 (Django).

**Request:**
```json
{
  "user_profile": {
    "user_id": 1,
    "age_group": "18-64",
    "intended_use": ["Student", "Personal"],
    "jurisdiction": "India"
  },
  "document_id": 10,
  "lambda": 0.5,
  "top_k": 5,
  "clauses": [
    {
      "clause_id": 101,
      "category": "Data Sharing with Third Parties",
      "original_text": "The company may share personal information...",
      "embedding": [0.021, -0.045, ...],
      "severity": null,
      "summary": "Data shared with advertisers."
    }
  ]
}
```

**Field Notes:**
- `age_group`: one of `under_13 | 13-17 | 18-64 | 65+`
- `intended_use`: one or more of `Personal | Student | Freelancer | Business | Parent of Minor`
- `jurisdiction`: one of `India | European Union | United States | Other`
- `lambda`: λ mixing weight ∈ [0, 1], default 0.5
- `embedding`: 384-dim float array from Member 4 (all-MiniLM-L6-v2). Leave `[]` for on-the-fly encoding.
- `severity`: float ∈ [0, 1] override, or `null` to use research paper table

**Response:**
```json
{
  "success": true,
  "user_id": 1,
  "document_id": 10,
  "ranking": [
    {
      "rank": 1,
      "clause_id": 101,
      "category": "Data Sharing with Third Parties",
      "severity": 0.80,
      "semantic_similarity": 0.7312,
      "legal_weight": 0.85,
      "relevance_score": 0.6125,
      "risk_level": "High",
      "formula_condition": "with_legal_weight",
      "original_text": "The company may share personal information...",
      "summary": "Data shared with advertisers.",
      "why_it_matters": "This clause explains how your personal information..."
    }
  ],
  "total_clauses": 1,
  "scoring_method": "Profile-Conditioned Relevance Score (Equation 1)"
}
```

**risk_level** values: `Critical | High | Medium | Low`
**formula_condition** values: `with_legal_weight | no_legal_weight`

---

### POST /api/personalization/score/

**Purpose:** Score a single clause. Used by Member 6 (Alerts) to get R(c',u) for changed clauses.

**Request:**
```json
{
  "user_profile": { ... },
  "clause": { "clause_id": 101, "category": "...", "original_text": "...", "embedding": [] },
  "lambda": 0.5
}
```

**Response:**
```json
{
  "success": true,
  "user_id": 1,
  "clause_id": 101,
  "category": "Data Sharing with Third Parties",
  "severity": 0.80,
  "semantic_similarity": 0.7312,
  "legal_weight": 0.85,
  "relevance_score": 0.6125,
  "risk_level": "High",
  "formula_condition": "with_legal_weight",
  "why_it_matters": "..."
}
```

---

### POST /api/personalization/compare/

**Purpose:** Compare rankings for 2+ profiles against the same document.

**Request:**
```json
{
  "profiles": [ {...}, {...} ],
  "document_id": 10,
  "clauses": [ {...} ],
  "lambda": 0.5
}
```

**Response:**
```json
{
  "success": true,
  "document_id": 10,
  "profiles_compared": 2,
  "comparison": [
    { "user_id": 1, "ranking": [ ... ] },
    { "user_id": 2, "ranking": [ ... ] }
  ]
}
```

---

## Embedding Compatibility

- **Model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Dimension:** 384 floats
- **Normalisation:** Unit norm (L2 normalised)
- **Member 4 contract:** Provide embeddings using the same model at the same dimension.
- **Validation:** The service validates embedding dimension on intake and rejects mismatched embeddings.

---

## Error Responses

All errors return HTTP 422 with:
```json
{
  "detail": "Human-readable error message"
}
```

Common causes:
- Invalid `age_group`, `jurisdiction`, or `intended_use` value.
- `lambda` outside [0, 1].
- Embedding dimension mismatch.
- Missing required fields.

---

## For Member 6 (Alerts)

To compute `R(c', u)` for a changed clause, call `POST /api/personalization/score/` with the updated clause. Member 6 is responsible for:
- Change direction weight `D(c')`
- Change magnitude `M(c')`
- Final alert score `A(c', u) = R(c', u) × D(c') × M(c')`
- Alert threshold logic
- Notification generation
