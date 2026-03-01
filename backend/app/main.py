"""Linkedge backend API.

This file provides demo analytics endpoints used by the React frontend.
Algorithms are intentionally transparent weighted formulas so they can be
replaced later with model-driven scoring over real financial datasets.
"""

from typing import List, Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# -----------------------------
# App bootstrap and middleware
# -----------------------------
app = FastAPI(title="Linkedge API", version="0.1.0")

# Allow frontend dev server to access the API in local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Input models for analytics
# -----------------------------
class QuarterlyFinancials(BaseModel):
    """Quarterly financial inputs from startup/business documents."""

    revenue: float = Field(..., ge=0)
    expenses: float = Field(..., ge=0)
    cash_reserves: float = Field(..., ge=0)
    debt: float = Field(..., ge=0)
    revenue_growth_pct: float = Field(..., ge=-100, le=500)


class FounderProfile(BaseModel):
    """Founder credibility profile built from KYC/compliance/docs signals."""

    years_experience: int = Field(..., ge=0, le=60)
    prior_exits: int = Field(..., ge=0, le=20)
    legal_flags: int = Field(..., ge=0, le=50)
    tax_compliance_score: float = Field(..., ge=0, le=100)
    identity_verification_score: float = Field(..., ge=0, le=100)


class ValuationInput(BaseModel):
    """Business valuation payload used for simplified per-share estimate."""

    annual_revenue: float = Field(..., ge=0)
    gross_margin_pct: float = Field(..., ge=0, le=100)
    cogs: float = Field(..., ge=0)
    annual_growth_pct: float = Field(..., ge=-50, le=300)
    shares_outstanding: int = Field(..., gt=0)


class InconsistencyInput(BaseModel):
    """Cross-document values for fraud/error inconsistency checks."""

    reported_revenue_tax: float = Field(..., ge=0)
    reported_revenue_bank: float = Field(..., ge=0)
    reported_revenue_statement: float = Field(..., ge=0)


class MatchInput(BaseModel):
    """Investor/startup feature vectors for AI-style matchmaking score."""

    investor_risk_tolerance: Literal["low", "medium", "high"]
    investor_ticket_size_k: float = Field(..., ge=1)
    startup_risk_level: Literal["low", "medium", "high"]
    startup_capital_needed_k: float = Field(..., ge=1)
    sector_alignment_score: float = Field(..., ge=0, le=100)


# -----------------------------
# Core scoring helper methods
# -----------------------------
def clamp(value: float, min_value: float = 0, max_value: float = 100) -> float:
    """Clamp float to a score range."""

    return max(min_value, min(max_value, value))


def risk_label(score: float) -> str:
    """Convert numeric score to human-readable risk class."""

    if score >= 75:
        return "Low Risk"
    if score >= 50:
        return "Moderate Risk"
    return "High Risk"


# -----------------------------
# Health endpoint
# -----------------------------
@app.get("/api/health")
def health() -> dict:
    """Simple API health check for deployment/runtime diagnostics."""

    return {"status": "ok", "service": "linkedge-api"}


# -----------------------------
# Survivability analysis
# -----------------------------
@app.post("/api/analytics/survivability")
def analyze_survivability(payload: QuarterlyFinancials) -> dict:
    """Score a business's quarterly survivability from core financial signals."""

    profit = payload.revenue - payload.expenses
    margin_pct = (profit / payload.revenue * 100) if payload.revenue else 0
    liquidity_ratio = (payload.cash_reserves + 1) / (payload.debt + 1)

    score = (
        0.35 * clamp(margin_pct + 50)  # profitability quality
        + 0.25 * clamp(payload.revenue_growth_pct + 50)  # trend momentum
        + 0.25 * clamp(liquidity_ratio * 20)  # runway / debt pressure
        + 0.15 * clamp((payload.cash_reserves / (payload.expenses + 1)) * 25)
    )

    return {
        "survivability_score": round(score, 2),
        "risk_band": risk_label(score),
        "signals": {
            "profit": round(profit, 2),
            "margin_pct": round(margin_pct, 2),
            "liquidity_ratio": round(liquidity_ratio, 2),
        },
    }


# -----------------------------
# Founder credibility analysis
# -----------------------------
@app.post("/api/analytics/founder-credibility")
def analyze_founder_credibility(payload: FounderProfile) -> dict:
    """Compute founder credibility from verification/compliance/history signals."""

    score = (
        0.20 * clamp(payload.years_experience * 6)
        + 0.20 * clamp(payload.prior_exits * 15)
        + 0.25 * payload.tax_compliance_score
        + 0.25 * payload.identity_verification_score
        - 0.20 * clamp(payload.legal_flags * 12)
    )
    score = clamp(score)

    return {
        "credibility_score": round(score, 2),
        "credibility_band": "Trusted" if score >= 70 else "Review Needed",
        "note": "For demo: increasing legal flags will reduce score in real time.",
    }


# -----------------------------
# Valuation engine
# -----------------------------
@app.post("/api/analytics/valuation")
def valuation_engine(payload: ValuationInput) -> dict:
    """Return simplified business valuation and implied per-share value."""

    ebitda_like = payload.annual_revenue * (payload.gross_margin_pct / 100) - payload.cogs
    growth_multiple = 2 + max(payload.annual_growth_pct, 0) / 30
    enterprise_value = max(ebitda_like, 0) * growth_multiple
    price_per_share = enterprise_value / payload.shares_outstanding

    return {
        "enterprise_value": round(enterprise_value, 2),
        "estimated_price_per_share": round(price_per_share, 4),
        "valuation_basis": {
            "ebitda_like": round(ebitda_like, 2),
            "growth_multiple": round(growth_multiple, 2),
        },
    }


# -----------------------------
# Financial document consistency
# -----------------------------
@app.post("/api/analytics/inconsistencies")
def detect_inconsistencies(payload: InconsistencyInput) -> dict:
    """Detect mismatch between tax, bank, and statement revenues."""

    values: List[float] = [
        payload.reported_revenue_tax,
        payload.reported_revenue_bank,
        payload.reported_revenue_statement,
    ]
    avg = sum(values) / len(values)
    max_delta_pct = max((abs(v - avg) / (avg + 1)) * 100 for v in values)

    flag = max_delta_pct > 12

    return {
        "max_variance_pct": round(max_delta_pct, 2),
        "inconsistency_flag": flag,
        "status": "Potential mismatch" if flag else "Documents consistent",
    }


# -----------------------------
# Investor-startup matchmaking
# -----------------------------
@app.post("/api/analytics/matchmaking")
def matchmaking(payload: MatchInput) -> dict:
    """Score fit quality between investor preferences and startup profile."""

    risk_map = {"low": 30, "medium": 65, "high": 95}
    investor_risk = risk_map[payload.investor_risk_tolerance]
    startup_risk = risk_map[payload.startup_risk_level]

    risk_fit = 100 - abs(investor_risk - startup_risk)
    ticket_fit = 100 - min(
        abs(payload.investor_ticket_size_k - payload.startup_capital_needed_k)
        / max(payload.startup_capital_needed_k, 1)
        * 100,
        100,
    )

    fit_score = 0.4 * risk_fit + 0.3 * ticket_fit + 0.3 * payload.sector_alignment_score

    return {
        "match_score": round(fit_score, 2),
        "recommendation": "Strong Match" if fit_score >= 75 else "Conditional Match",
        "explainability": {
            "risk_fit": round(risk_fit, 2),
            "ticket_fit": round(ticket_fit, 2),
            "sector_fit": round(payload.sector_alignment_score, 2),
        },
    }


# -----------------------------
# Visibility and market demand
# -----------------------------
@app.get("/api/analytics/visibility")
def visibility_feed() -> dict:
    """Return top businesses surfaced by the visibility engine."""

    return {
        "hot_now": [
            {"name": "GreenPulse Foods", "sector": "FoodTech", "traction": 92},
            {"name": "NovaCare AI", "sector": "HealthTech", "traction": 89},
            {"name": "Orbit Ledger", "sector": "FinTech", "traction": 87},
        ]
    }


@app.get("/api/analytics/market-demand")
def market_demand() -> dict:
    """Return trending sectors/products to validate market demand signals."""

    return {
        "trending_sectors": [
            {"sector": "HealthTech", "change_pct": 4.1},
            {"sector": "FinTech", "change_pct": 2.7},
            {"sector": "ClimateTech", "change_pct": -1.3},
            {"sector": "Creator Commerce", "change_pct": 3.6},
        ]
    }
