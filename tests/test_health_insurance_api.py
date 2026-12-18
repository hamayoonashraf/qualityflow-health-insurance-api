import socket
import subprocess
import sys
import time
from datetime import timedelta
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from test_health_insurance_api_data import load_csv


PROJECT_DIR = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8765"


@pytest.fixture(scope="session")
def api_server():
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.main:app", "--host", "127.0.0.1", "--port", "8765"],
        cwd=PROJECT_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", 8765), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)
    else:
        process.kill()
        raise RuntimeError("Synthetic API server did not start")
    yield
    process.terminate()
    process.wait(timeout=10)


@pytest.fixture(scope="session")
def playwright_api(api_server):
    with sync_playwright() as playwright:
        context = playwright.request.new_context(base_url=BASE_URL)
        yield context
        context.dispose()


def create_quote(api, age, plan):
    response = api.post("/quotes", data={"age": age, "plan": plan})
    return response


def create_policy(api, quote_id):
    return api.post("/policies", data={"quote_id": quote_id})


def create_claim(api, policy_id, incident_id, incident_date, amount):
    return api.post(
        f"/policies/{policy_id}/claims",
        data={
            "incident_id": incident_id,
            "incident_date": incident_date.isoformat(),
            "amount": amount,
        },
    )


_, quote_rows = load_csv("quotes.csv")


@pytest.mark.parametrize("row", quote_rows, ids=[row["case_id"] for row in quote_rows])
def test_quote_age_and_premium(playwright_api, row):
    # What/Why/Expected: validate each CSV age boundary and premium band result.
    response = create_quote(playwright_api, int(row["age"]), row["plan"])
    assert response.status == int(row["expected_status"])
    if response.ok:
        assert response.json()["premium"] == float(row["premium"])


def test_policy_lifecycle(playwright_api):
    # What/Why/Expected: TC-008 issues an Active 12-month policy from an accepted quote.
    quote = create_quote(playwright_api, 40, "Standard")
    assert quote.status == 201
    policy = create_policy(playwright_api, quote.json()["id"])
    assert policy.status == 201
    assert policy.json()["status"] == "Active"
    assert policy.json()["quote_id"] == quote.json()["id"]
    assert policy.json()["end_date"] > policy.json()["start_date"]


_, claim_rows = load_csv("claims.csv")


@pytest.mark.parametrize(
    "row",
    claim_rows,
    ids=[row["case_id"] for row in claim_rows],
)
def test_claim_waiting_and_limit(playwright_api, row):
    # What/Why/Expected: validate waiting period and annual remaining-limit boundaries.
    quote = create_quote(playwright_api, 40, "Basic")
    policy = create_policy(playwright_api, quote.json()["id"])
    policy_data = policy.json()
    incident_date = __import__("datetime").date.fromisoformat(policy_data["start_date"]) + timedelta(
        days=int(row["day_offset"])
    )
    response = create_claim(
        playwright_api,
        policy_data["id"],
        row["incident_id"],
        incident_date,
        float(row["amount"]),
    )
    assert response.status == int(row["expected_status"])


def test_duplicate_claim_is_rejected(playwright_api):
    # What/Why/Expected: TC-014 rejects reuse of an incident ID on the same policy.
    quote = create_quote(playwright_api, 40, "Basic")
    policy = create_policy(playwright_api, quote.json()["id"]).json()
    incident_date = __import__("datetime").date.fromisoformat(policy["start_date"]) + timedelta(days=30)
    first = create_claim(playwright_api, policy["id"], "duplicate-id", incident_date, 500)
    duplicate = create_claim(playwright_api, policy["id"], "duplicate-id", incident_date, 500)
    assert first.status == 201
    assert duplicate.status == 409


_, status_rows = load_csv("statuses.csv")


@pytest.mark.parametrize(
    "row", status_rows, ids=[row["case_id"] for row in status_rows]
)
def test_claim_status_transitions(playwright_api, row):
    # What/Why/Expected [TC-016 to TC-019 and TC-025]: validate approved transitions and reject unapproved transitions, including Approved -> Rejected.
    quote = create_quote(playwright_api, 40, "Basic")
    policy = create_policy(playwright_api, quote.json()["id"]).json()
    incident_date = __import__("datetime").date.fromisoformat(policy["start_date"]) + timedelta(days=30)
    claim = create_claim(
        playwright_api, policy["id"], f"status-{row['case_id']}", incident_date, 100
    ).json()

    if row["current_status"] == "Under Review":
        setup = playwright_api.patch(f"/claims/{claim['id']}", data={"status": "Under Review"})
        assert setup.status == 200
    elif row["current_status"] == "Approved":
        assert playwright_api.patch(f"/claims/{claim['id']}", data={"status": "Under Review"}).status == 200
        assert playwright_api.patch(f"/claims/{claim['id']}", data={"status": "Approved"}).status == 200

    response = playwright_api.patch(f"/claims/{claim['id']}", data={"status": row["next_status"]})
    assert response.status == int(row["expected_status"])


_, security_rows = load_csv("security.csv")


@pytest.mark.parametrize(
    "row", security_rows, ids=[row["case_id"] for row in security_rows]
)
def test_security_payloads(playwright_api, row):
    # What/Why/Expected: reject malformed JSON and oversized textual incident IDs.
    if row["check"] == "malformed-json":
        quote = create_quote(playwright_api, 40, "Basic")
        policy = create_policy(playwright_api, quote.json()["id"]).json()
        response = playwright_api.post(
            f"/policies/{policy['id']}/claims",
            data="{bad",
            headers={"Content-Type": "application/json"},
        )
    else:
        quote = create_quote(playwright_api, 40, "Basic")
        policy = create_policy(playwright_api, quote.json()["id"]).json()
        incident_date = __import__("datetime").date.fromisoformat(policy["start_date"]) + timedelta(days=30)
        response = create_claim(
            playwright_api,
            policy["id"],
            "x" * 129,
            incident_date,
            100,
        )
    assert response.status == int(row["expected_status"])


def test_policy_and_claim_readback(playwright_api):
    # What/Why/Expected: created policy and claim resources are readable by ID.
    quote = create_quote(playwright_api, 40, "Standard")
    policy = create_policy(playwright_api, quote.json()["id"])
    policy_data = policy.json()
    incident_date = __import__("datetime").date.fromisoformat(policy_data["start_date"]) + timedelta(days=30)
    claim = create_claim(playwright_api, policy_data["id"], "readback-id", incident_date, 100)
    assert policy.status == 201
    assert claim.status == 201
    assert playwright_api.get(f"/policies/{policy_data['id']}").status == 200
    assert playwright_api.get(f"/claims/{claim.json()['id']}").status == 200


_, performance_rows = load_csv("performance.csv")


@pytest.mark.parametrize(
    "row", performance_rows, ids=[row["case_id"] for row in performance_rows]
)
def test_read_responsiveness(playwright_api, row):
    # What/Why/Expected: basic local GET smoke check completes within the CSV limit.
    quote = create_quote(playwright_api, 40, "Basic")
    policy = create_policy(playwright_api, quote.json()["id"])
    policy_data = policy.json()
    incident_date = __import__("datetime").date.fromisoformat(policy_data["start_date"]) + timedelta(days=30)
    claim = create_claim(playwright_api, policy_data["id"], f"perf-{row['case_id']}", incident_date, 100)
    endpoint = (
        f"/policies/{policy_data['id']}"
        if row["case_id"] == "TC-023"
        else f"/claims/{claim.json()['id']}"
    )
    started = time.perf_counter()
    response = playwright_api.get(endpoint)
    elapsed = time.perf_counter() - started
    assert response.status == 200
    assert elapsed < float(row["limit_seconds"])
