# Legal Mapping Documentation

> **DISCLAIMER**
> The legal weights documented here are **illustrative starting points** derived from the research paper methodology.
> They **do NOT constitute legal advice, compliance determinations, or official interpretations** of any law.
> These mappings must be reviewed and updated by qualified legal professionals whenever applicable laws or regulations change.

---

## Purpose

The legal weight `L(c, j_u, b_u)` reflects how important a clause category is to a user based on their jurisdiction and age group. It captures the **regulatory emphasis** placed on certain types of clauses by different legal frameworks.

---

## Jurisdiction Weight Table

### India – Digital Personal Data Protection Act, 2023 (DPDPA) / DPDP Rules, 2025

The DPDPA emphasises user consent, notice requirements, data fiduciaries' obligations, children's data protection, and data principal rights.

| Clause Category | Weight |
|-----------------|:------:|
| Data Collection | 0.90 |
| Data Sharing with Third Parties | 0.85 |
| Data Retention | 0.80 |
| Children and Age | 0.80 |
| Unilateral Change of Terms | 0.65 |
| Arbitration and Jurisdiction | 0.70 |
| Liability Limitation | 0.60 |
| Account Termination | 0.55 |
| Content License | 0.50 |
| Auto-renewal and Fees | 0.45 |

### European Union – GDPR (2016/679)

The GDPR places the highest emphasis on lawful basis for processing, international data transfers, and data subject rights.

| Clause Category | Weight |
|-----------------|:------:|
| Data Collection | 0.95 |
| Data Sharing with Third Parties | 0.95 |
| Data Retention | 0.90 |
| Children and Age | 0.85 |
| Unilateral Change of Terms | 0.75 |
| Arbitration and Jurisdiction | 0.75 |
| Content License | 0.60 |
| Liability Limitation | 0.70 |
| Account Termination | 0.60 |
| Auto-renewal and Fees | 0.55 |

### United States – COPPA (1998, amended 2013)

COPPA specifically focuses on children's online privacy. For general adult clauses, US law places emphasis on arbitration provisions.

| Clause Category | Weight |
|-----------------|:------:|
| Children and Age | 0.95 |
| Arbitration and Jurisdiction | 0.80 |
| Liability Limitation | 0.75 |
| Data Collection | 0.70 |
| Data Sharing with Third Parties | 0.65 |
| Unilateral Change of Terms | 0.60 |
| Data Retention | 0.55 |
| Content License | 0.55 |
| Account Termination | 0.50 |
| Auto-renewal and Fees | 0.50 |

### Other / Unknown Jurisdiction

No legal weights are applied. The formula falls back to:
`R = S × max(0, cos(e_c, e_u))`

---

## Age-Band Multipliers

| Age Group | Clause Category | Multiplier |
|-----------|-----------------|:----------:|
| under_13 | Children and Age | 1.5× |
| under_13 | Data Collection | 1.3× |
| under_13 | Data Sharing with Third Parties | 1.3× |
| under_13 | Data Retention | 1.2× |
| 13-17 | Children and Age | 1.3× |
| 13-17 | Data Collection | 1.1× |
| 13-17 | Data Sharing with Third Parties | 1.1× |
| 65+ | Auto-renewal and Fees | 1.3× |
| 65+ | Arbitration and Jurisdiction | 1.2× |
| 65+ | Liability Limitation | 1.2× |
| All others | Any | 1.0× (default) |

Final legal weight = `min(1.0, base × multiplier)`.

---

## How to Update Legal Weights

1. Edit `app/legal_mapping/jurisdiction_mapping.py` for jurisdiction weights.
2. Edit `app/legal_mapping/age_mapping.py` for age multipliers.
3. Update the version in `LEGAL_MAPPING_VERSION` environment variable.
4. Document the legal change and the date it took effect.
5. Re-run evaluation to verify that the updated weights improve nDCG@k.

---

## Important Limitations

1. These weights are based on a **reading of the research paper**, not a formal legal analysis.
2. Legal relevance is **not the same as legal compliance**. A high legal weight means the clause category is frequently regulated by this framework, not that the specific clause text is compliant or non-compliant.
3. Laws change. The DPDPA Rules 2025 were still being implemented at the time of writing. These mappings will require updates as the regulatory landscape evolves.
4. The "United States" mapping focuses on COPPA. Other US regulations (e.g., CCPA/CPRA in California) are not currently modelled.
