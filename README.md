# demo-health-insurance-api

[![Health insurance API CI](https://github.com/hamayoonashraf/qualityflow-health-insurance-api/actions/workflows/ci.yml/badge.svg)](https://github.com/hamayoonashraf/qualityflow-health-insurance-api/actions/workflows/ci.yml)

A QA demo project: a small synthetic health insurance API (FastAPI, in-memory storage) and an automated API test suite built with QualityFlow. It does not represent a real insurer, and all data is synthetic.

## What it covers

The API supports the main flow below. The tests check the business rules at each step.

1. Create a quote from age and plan (Basic or Standard).
2. Issue a 12-month policy from the quote.
3. File a claim on an active policy.
4. Move the claim through its statuses.
5. Read the policy and claim back.

Rules under test:

- Ages 18 to 65 are accepted. Other ages return 422.
- Premium is 1000 multiplied by an age-band factor: 1.0 (18-30), 1.2 (31-45), 1.5 (46-55), 1.8 (56-65).
- Annual limits are 10,000 (Basic) and 25,000 (Standard).
- Claims are accepted from policy day 30 and must fall inside the policy period.
- Claims above the remaining annual limit are rejected, and so is a repeated incident ID on the same policy (409).
- Allowed status paths: Submitted to Under Review or Rejected; Under Review to Approved or Rejected; Approved to Paid. Rejected and Paid are final. Any other move returns 409.

## Test suite

25 automated tests, written as pytest tests that call the API through Playwright's `APIRequestContext`. No browser is launched.

| Area | Cases | What is checked |
| --- | --- | --- |
| Quotes and policy | TC-001 to TC-008 | Age boundaries (17, 18, 65, 66), age-band premiums, policy issue |
| Claims | TC-009 to TC-015 | Waiting period boundary, annual limit, duplicate incident |
| Status transitions | TC-016 to TC-019, TC-025 | Allowed and blocked paths, including Approved to Rejected (409) |
| Security and readback | TC-020 to TC-022 | Policy and claim readback, malformed JSON, oversized incident ID |
| Performance smoke | TC-023, TC-024 | Policy and claim reads within 2 seconds on the local service |

Test inputs are CSV files under `data/` (quotes, claims, statuses, security, performance). Full case descriptions are in [`tests/testcases.md`](tests/testcases.md).

## Latest result

All 25 tests passed locally (see [`release-checklist.md`](release-checklist.md)). One defect is recorded in [`defect.md`](defect.md): DEF-001, a test-harness problem (the test's uvicorn subprocess output was not consumed), fixed and retested. No application defect was found.

## Tech stack

- Python 3.11 or later (CI uses 3.13)
- FastAPI and uvicorn (the API)
- pytest and pytest-html (test runner and HTML report)
- Playwright for Python (API requests only)
- GitHub Actions (CI)

## Run locally

Install the project and its dependencies:

```powershell
python -m pip install -e .
```

Start the API (optional, for manual checks at http://127.0.0.1:8000/docs):

```powershell
python -m uvicorn src.main:app --reload
```

Run the tests. The suite starts its own copy of the API:

```powershell
python -m pytest
```

The HTML report is written to `playwright-report/report.html`.

## CI

The workflow in `.github/workflows/ci.yml` runs on every push and pull request. It installs the project, runs `python -m pytest` and uploads the report as an artifact (kept for 7 days).

## Project layout

```
src/main.py                  FastAPI service (in-memory)
tests/                       pytest suite and test case descriptions
data/                        synthetic CSV test data
.github/workflows/ci.yml     CI workflow
defect.md                    defect record
release-checklist.md         latest validation summary
```

## Limitations

- In-memory data only: no database, and data is lost when the service stops.
- No real insurer integration, real personal data or real payments.
- No browser UI testing.
- Performance checks are local smoke checks, not load tests.
- Not intended for production deployment.
