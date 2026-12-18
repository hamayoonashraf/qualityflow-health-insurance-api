# Directive

## Scope

`demo-health-insurance-api` is a local synthetic FastAPI mock with in-memory storage. It provides quote, policy, claim, status, and readback endpoints.

Confirmed rules include:

- Applicant ages 18-65 inclusive
- Base premium 1000 with factors 1.0, 1.2, 1.5, and 1.8
- Basic and Standard annual limits of 10000 and 25000
- 30-day waiting period with day 30 eligible
- Duplicate incident IDs rejected
- Confirmed claim-status transition matrix
- Submitted, Under Review, Approved, and Paid claims consume remaining limit; Rejected claims do not

## Implementation summary

- Application: `src/main.py`
- Project dependencies: `pyproject.toml`
- CSV inputs: `data/`
- API tests: `tests/test_health_insurance_api.py`
- CSV loader: `tests/test_health_insurance_api_data.py`
- Test specification: `tests/testcases.md`
- Workflow guide: [demo-health-insurance-api Workflow.md](demo-health-insurance-api%20Workflow.md)
- Workflow diagram: [demo-health-insurance-api Workflow.svg](demo-health-insurance-api%20Workflow.svg)

## Validation

Latest command: `python -m pytest -q`

Latest result: 25 passed in 8.69 seconds.

HTML report: `playwright-report/report.html` (pytest-html because this suite uses pytest with Playwright Python APIRequestContext).

Latest suite expansion: TC-025 was added to verify that an Approved claim cannot transition to Rejected. The CSV row is `data/statuses.csv` row `TC-025`, and the pass is documented in `tests/testcases.md`.

Before the approved test-harness fix, the suite produced 18 passes and 6 timeout failures. The original and reproducible rerun evidence is preserved under `failure-evidence/run-20261218-1756/` and `failure-evidence/run-20261218-1813/`. The retest is documented under `failure-evidence/run-20261218-1814/`.

## Limitations

- Local synthetic mock only
- In-memory data is process-local
- No production or external-provider validation
- No browser UI coverage
- No database, real payments, real insurers, or real personal data
