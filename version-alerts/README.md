
# ClauseLens - Version Alerts

## Member 6: Version Tracking, Change Detection and Alerts

This module is responsible for comparing policy versions, detecting changes and identifying potentially risky policy updates.

## Implemented Features

1. HTML policy text extraction using BeautifulSoup.
2. SHA-256 content hashing.
3. Policy version comparison using Python difflib.
4. Detection of added, removed, modified and unchanged clauses.
5. Preliminary privacy risk direction analysis.
6. Risk magnitude scoring.
7. FastAPI endpoints for policy comparison and change impact analysis.

## Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- BeautifulSoup
- SHA-256
- difflib
- Pytest

## Installation

```bash
cd version-alerts
python -m venv venv
pip install -r requirements.txt
```

## Run the Application

```bash
python -m uvicorn app.main:app --reload --port 8003
```

Swagger documentation:

http://127.0.0.1:8003/docs

## Run Tests

```bash
python -m pytest tests/test_change_impact.py -v
```

## Current Testing Status

Four automated tests passed, covering policy comparison and change impact analysis.

## Limitations

Risk direction and magnitude currently use preliminary keyword-based rules. Results are indicators for further review, not legal conclusions.

## Developer

Member 6 - Version Tracking and Change Detection
