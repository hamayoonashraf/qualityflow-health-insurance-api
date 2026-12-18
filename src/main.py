from datetime import date, timedelta
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="Synthetic Health Insurance API")

AGE_FACTORS = {
    (18, 30): 1.0,
    (31, 45): 1.2,
    (46, 55): 1.5,
    (56, 65): 1.8,
}
PLAN_LIMITS = {"Basic": 10_000.0, "Standard": 25_000.0}
quotes: dict[str, dict] = {}
policies: dict[str, dict] = {}
claims: dict[str, dict] = {}


class QuoteRequest(BaseModel):
    age: int
    plan: Literal["Basic", "Standard"]


class PolicyRequest(BaseModel):
    quote_id: str


class ClaimRequest(BaseModel):
    incident_id: str = Field(min_length=1, max_length=128)
    incident_date: date
    amount: float


class ClaimStatusRequest(BaseModel):
    status: Literal["Submitted", "Under Review", "Approved", "Rejected", "Paid"]


def age_factor(age: int) -> float:
    for (low, high), factor in AGE_FACTORS.items():
        if low <= age <= high:
            return factor
    raise HTTPException(status_code=422, detail="Applicant age must be between 18 and 65")


@app.post("/quotes", status_code=201)
def create_quote(request: QuoteRequest):
    factor = age_factor(request.age)
    quote_id = str(uuid4())
    quote = {
        "id": quote_id,
        "age": request.age,
        "plan": request.plan,
        "annual_limit": PLAN_LIMITS[request.plan],
        "premium": 1000.0 * factor,
        "accepted": False,
        "issued": False,
    }
    quotes[quote_id] = quote
    return quote


@app.post("/policies", status_code=201)
def issue_policy(request: PolicyRequest):
    quote = quotes.get(request.quote_id)
    if quote is None:
        raise HTTPException(status_code=404, detail="Quote not found")
    if quote["issued"]:
        raise HTTPException(status_code=409, detail="Quote has already been used")
    quote["accepted"] = True
    quote["issued"] = True
    policy_id = str(uuid4())
    policy = {
        "id": policy_id,
        "quote_id": quote["id"],
        "plan": quote["plan"],
        "annual_limit": quote["annual_limit"],
        "status": "Active",
        "start_date": date.today(),
        "end_date": date.today() + timedelta(days=365),
    }
    policies[policy_id] = policy
    return policy


@app.post("/policies/{policy_id}/claims", status_code=201)
def file_claim(policy_id: str, request: ClaimRequest):
    policy = policies.get(policy_id)
    if policy is None:
        raise HTTPException(status_code=404, detail="Policy not found")
    if policy["status"] != "Active":
        raise HTTPException(status_code=409, detail="Policy is not active")

    if not (policy["start_date"] <= request.incident_date <= policy["end_date"]):
        raise HTTPException(status_code=422, detail="Incident is outside the policy period")
    waiting_end = policy["start_date"] + timedelta(days=30)
    if request.incident_date < waiting_end:
        raise HTTPException(status_code=422, detail="30-day waiting period has not ended")
    if request.amount <= 0:
        raise HTTPException(status_code=422, detail="Claim amount must be positive")

    duplicate = any(
        claim["policy_id"] == policy_id and claim["incident_id"] == request.incident_id
        for claim in claims.values()
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="Duplicate incident ID")

    reserved = sum(
        claim["amount"]
        for claim in claims.values()
        if claim["policy_id"] == policy_id and claim["status"] != "Rejected"
    )
    if reserved + request.amount > policy["annual_limit"]:
        raise HTTPException(status_code=422, detail="Claim exceeds the remaining annual limit")

    claim_id = str(uuid4())
    claim = {
        "id": claim_id,
        "policy_id": policy_id,
        "incident_id": request.incident_id,
        "incident_date": request.incident_date,
        "amount": request.amount,
        "status": "Submitted",
    }
    claims[claim_id] = claim
    return claim


@app.patch("/claims/{claim_id}")
def update_claim_status(claim_id: str, request: ClaimStatusRequest):
    claim = claims.get(claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    current = claim["status"]
    allowed = {
        "Submitted": {"Under Review", "Rejected"},
        "Under Review": {"Approved", "Rejected"},
        "Approved": {"Paid"},
        "Rejected": set(),
        "Paid": set(),
    }
    if request.status not in allowed[current]:
        raise HTTPException(status_code=409, detail="Invalid claim status transition")
    claim["status"] = request.status
    return claim


@app.get("/policies/{policy_id}")
def get_policy(policy_id: str):
    policy = policies.get(policy_id)
    if policy is None:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    claim = claims.get(claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim
