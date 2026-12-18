# Release Checklist

## Latest validation

- Command: `python -m pytest -q`
- Result: 25 passed in 8.69 seconds
- Run mode: Service-only API; no browser launched
- HTML report: `playwright-report/report.html` (pytest-html; the service-only suite does not use the Playwright test runner)
- Data: Synthetic CSV under `data/`
- Test specification: `tests/testcases.md`

## Coverage

- 21 functional and status-transition cases, including TC-025 for `Approved -> Rejected`
- 2 security payload checks
- 2 local responsiveness smoke checks

## Open blockers

- None verified in the latest passing run
- The Playwright browser package is installed, but no browser executable or browser page was used

## Untested areas

- Real insurer integrations
- Real personal or financial data
- Production deployment
- Browser UI behavior
- External services
- Database persistence
- CI execution
