# demo-health-insurance-api Workflow

## Purpose

This project provides a local synthetic health insurance API for focused Playwright API testing. It does not represent a real insurer or transaction system.

## Main flow

![demo-health-insurance-api workflow](demo-health-insurance-api%20Workflow.svg)

1. Create a quote with age and plan.
2. Accept and issue a policy from the quote.
3. File a claim for an active, eligible policy.
4. Advance the claim through approved status transitions.
5. Read policy and claim records back.

## Rules

- Ages 18-65 are eligible.
- Premium uses the 1000 base rate and the configured age-band factor.
- Basic and Standard limits are 10000 and 25000.
- Claims become eligible on policy day 30 and remain eligible through policy day 365.
- Remaining-limit and duplicate-incident rules are enforced.
- Rejected and Paid are terminal claim statuses.

## Test locations

Approved runnable tests will be placed under `tests/`; scenario inputs must use workflow-specific CSV files under `data/`.

## Commands

- Run API: `python -m uvicorn src.main:app --reload`
- Run tests: `python -m pytest`
