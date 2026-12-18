# Defect Record

## DEF-001 — Uvicorn test-harness output pipe blockage

- Status: Resolved and verified
- Type: Test infrastructure
- Evidence impact: The first full run and a reproducible rerun stopped responding after 18 passes, causing 6 Playwright APIRequestContext 30-second timeouts. TC-019 and the remaining failing cases passed when isolated or grouped, indicating the failure was not a confirmed application defect.
- Root cause: The pytest uvicorn subprocess fixture attached stdout and stderr to PIPE handles that were not consumed. This risked blocking later subprocess output. The exact fix redirects both streams to DEVNULL.
- Reproduction steps:
  1. Run `python -m pytest -q` with the original fixture in `tests/test_health_insurance_api.py`.
  2. Observe 18 passes followed by 6 API request timeouts.
- Expected: The approved complete suite completes with 24 passing cases.
- Actual before fix: 18 passed and 6 failed with 30-second API request timeouts.
- Approved fix summary: Changed `tests/test_health_insurance_api.py` uvicorn subprocess output from PIPE to DEVNULL.
- Files changed: `tests/test_health_insurance_api.py`
- Original evidence:
  - [First run](failure-evidence/run-20261218-1756/pytest-output.txt)
  - [Reproducible rerun](failure-evidence/run-20261218-1813/pytest-output.txt)
- Retest evidence:
  - [Passing complete run](failure-evidence/run-20261218-1814/pytest-output.txt)
- Resolution: Resolved. The focused TC-019 and remaining-case checks passed, and the complete suite passed 24/24 after the fix.

## Verified application defects

No application defect was verified in the latest run. The suite passed 25/25, covering 21 functional/status-transition cases, 2 security payload checks, and 2 local responsiveness checks after the test-harness fix. TC-025 verified that an Approved claim cannot transition to Rejected and returned the expected 409 response.
