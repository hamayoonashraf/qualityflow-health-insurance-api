# Test Cases

The suite covers local synthetic API behavior through Playwright Python APIRequestContext. It does not launch a browser.

## Quotes and policy lifecycle

- **TC-001 — Reject age 17**
  - Purpose: enforce lower age boundary.
  - Category: Negative, edge.
  - Prerequisite: synthetic API running.
  - Data: `data/quotes.csv`, row TC-001.
  - Steps: POST `/quotes` with age 17 and Basic; verify 422.
  - Automated test: `tests/test_health_insurance_api.py::test_quote_age_and_premium[TC-001]`
- **TC-002 — Accept age 18**
  - Purpose: verify inclusive lower boundary and Basic premium.
  - Category: Positive, edge.
  - Data: `data/quotes.csv`, row TC-002.
  - Steps: POST `/quotes`; verify 201 and premium 1000.
  - Automated test: `tests/test_health_insurance_api.py::test_quote_age_and_premium[TC-002]`
- **TC-003 — Accept age 65**
  - Purpose: verify inclusive upper boundary and 56-65 factor.
  - Category: Positive, edge.
  - Data: `data/quotes.csv`, row TC-003.
  - Steps: POST `/quotes`; verify 201 and premium 1800.
  - Automated test: `tests/test_health_insurance_api.py::test_quote_age_and_premium[TC-003]`
- **TC-004 — Reject age 66**
  - Purpose: enforce upper age boundary.
  - Category: Negative, edge.
  - Data: `data/quotes.csv`, row TC-004.
  - Steps: POST `/quotes`; verify 422.
  - Automated test: `tests/test_health_insurance_api.py::test_quote_age_and_premium[TC-004]`
- **TC-005 to TC-007 — Age-band premiums**
  - Purpose: verify ages 31, 46, and 56 use factors 1.2, 1.5, and 1.8.
  - Category: Positive, boundary.
  - Data: `data/quotes.csv`, rows TC-005 through TC-007.
  - Steps: POST `/quotes`; verify status and premium from the row.
  - Automated test: `tests/test_health_insurance_api.py::test_quote_age_and_premium`
- **TC-008 — Issue policy from quote**
  - Purpose: verify a valid quote issues one Active 12-month policy.
  - Category: Positive.
  - Steps: create a quote, POST `/policies`, verify Active status and end date after start date.
  - Automated test: `tests/test_health_insurance_api.py::test_policy_lifecycle`

## Claims

- **TC-009 — Waiting day 29**
  - Purpose: reject claims before waiting period completion.
  - Data: `data/claims.csv`, TC-009.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_waiting_and_limit[TC-009]`
- **TC-010 — Waiting day 30**
  - Purpose: accept claims on the inclusive waiting boundary.
  - Data: `data/claims.csv`, TC-010.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_waiting_and_limit[TC-010]`
- **TC-011 — Waiting day 31**
  - Purpose: accept claims after waiting period completion.
  - Data: `data/claims.csv`, TC-010.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_waiting_and_limit[TC-010]`
- **TC-012 — Exact annual limit**
  - Purpose: allow a claim equal to the remaining Basic limit.
  - Data: `data/claims.csv`, TC-012.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_waiting_and_limit[TC-012]`
- **TC-013 — Above annual limit**
  - Purpose: reject a claim above the remaining Basic limit.
  - Data: `data/claims.csv`, TC-013.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_waiting_and_limit[TC-013]`
- **TC-014 — Under annual limit**
  - Purpose: accept a claim below the remaining Basic limit.
  - Data: `data/claims.csv`, TC-014.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_waiting_and_limit[TC-014]`
- **TC-015 — Duplicate incident**
  - Purpose: reject reuse of an incident ID on the same policy.
  - Steps: file one claim, then submit the same incident ID again; verify 409.
  - Automated test: `tests/test_health_insurance_api.py::test_duplicate_claim_is_rejected`

## Status transitions

- **TC-016 to TC-019**
  - Purpose: exercise Submitted, Under Review, Approved, Paid, and Rejected transition paths.
  - Category: Negative/positive status transitions.
  - Data: `data/statuses.csv`, rows TC-016 through TC-019.
  - Expected: only transitions in the confirmed matrix are accepted; all others return 409.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_status_transitions`
- **TC-025 — Reject Approved to Rejected transition**
  - Purpose: verify that an Approved claim cannot move to terminal Rejected status.
  - Category: Negative status transition.
  - Prerequisite: synthetic API running.
  - Synthetic test data: `data/statuses.csv`, row TC-025.
  - Steps:
    1. Create a quote and policy.
    2. File a claim and advance it to Under Review.
    3. Advance the claim to Approved.
    4. PATCH the claim status to Rejected.
  - Expected result: the final PATCH returns 409 and does not change the Approved status.
  - Automated test: `tests/test_health_insurance_api.py::test_claim_status_transitions[TC-025]`

## Security and readback

- **TC-020 — Policy and claim readback**
  - Purpose: verify created resources are readable.
  - Automated test: `tests/test_health_insurance_api.py::test_policy_and_claim_readback`
- **TC-021 — Malformed JSON**
  - Purpose: reject malformed JSON with 422.
  - Data: `data/security.csv`, TC-021.
  - Automated test: `tests/test_health_insurance_api.py::test_security_payloads[TC-021]`
- **TC-022 — Oversized incident ID**
  - Purpose: reject incident text above 128 characters.
  - Data: `data/security.csv`, TC-022.
  - Automated test: `tests/test_health_insurance_api.py::test_security_payloads[TC-022]`
## Performance smoke checks

- **TC-023 — Policy GET within 2 seconds**
  - Purpose: basic synthetic API responsiveness.
  - Data: `data/performance.csv`, TC-023.
  - Automated test: `tests/test_health_insurance_api.py::test_read_responsiveness[TC-023]`
- **TC-024 — Claim GET within 2 seconds**
  - Purpose: basic synthetic API responsiveness.
  - Data: `data/performance.csv`, TC-024.
  - Automated test: `tests/test_health_insurance_api.py::test_read_responsiveness[TC-024]`
