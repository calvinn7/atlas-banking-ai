"""Banking service — loads mock data and provides account / transaction operations."""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime, timedelta

DATA_DIR = Path(__file__).parent.parent / "data"

# ---------------------------------------------------------------------------
# In-memory data store (loaded once at import)
# ---------------------------------------------------------------------------
_accounts: list[dict] = []
_transactions: list[dict] = []


def _load_data() -> None:
    global _accounts, _transactions
    with open(DATA_DIR / "accounts.json", "r") as f:
        _accounts = json.load(f)
    with open(DATA_DIR / "transactions.json", "r") as f:
        _transactions = json.load(f)

    # Shift transaction dates so they are always recent relative to today.
    # This ensures the 30-day default filter always returns results in demos.
    if _transactions:
        newest = max(t["date"] for t in _transactions)
        newest_date = datetime.strptime(newest, "%Y-%m-%d").date()
        today = datetime.now().date()
        offset = today - newest_date
        if offset.days > 0:
            for t in _transactions:
                original = datetime.strptime(t["date"], "%Y-%m-%d").date()
                t["date"] = (original + offset).strftime("%Y-%m-%d")


_load_data()


# ---------------------------------------------------------------------------
# Public API used by agent tools
# ---------------------------------------------------------------------------

class BankingService:
    """Stateless facade over the in-memory mock data."""

    @staticmethod
    def list_accounts() -> list[dict]:
        """Return a summary of every account (for demo account picker)."""
        return [
            {
                "account_id": a["account_id"],
                "customer_name": a["customer_name"],
                "account_type": a["account_type"],
                "currency": a["currency"],
                "country": a["country"],
            }
            for a in _accounts
        ]

    @staticmethod
    def get_account(account_id: str) -> Optional[dict]:
        """Look up a single account by ID."""
        for a in _accounts:
            if a["account_id"] == account_id:
                return a
        return None

    @staticmethod
    def get_balance(account_id: str) -> Optional[dict]:
        """Return balance information for an account."""
        acct = BankingService.get_account(account_id)
        if not acct:
            return None
        return {
            "account_id": acct["account_id"],
            "customer_name": acct["customer_name"],
            "account_type": acct["account_type"],
            "currency": acct["currency"],
            "balance": acct["balance"],
            "available_balance": acct["available_balance"],
            "status": acct["status"],
        }

    @staticmethod
    def get_transactions(
        account_id: str,
        days: int = 30,
        limit: int = 10,
        category: Optional[str] = None,
    ) -> list[dict]:
        """Return recent transactions for an account, optionally filtered."""
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        txns = [
            t
            for t in _transactions
            if t["account_id"] == account_id and t["date"] >= cutoff
        ]
        if category:
            txns = [t for t in txns if t["category"] == category]
        txns.sort(key=lambda t: t["date"], reverse=True)
        return txns[:limit]

    @staticmethod
    def check_fraud_alerts(account_id: str) -> dict:
        """Check for flagged transactions and return an alert summary."""
        flagged = [
            t for t in _transactions
            if t["account_id"] == account_id and t.get("flag")
        ]
        under_review = [
            t for t in _transactions
            if t["account_id"] == account_id and t.get("status") == "under_review"
        ]
        return {
            "account_id": account_id,
            "total_alerts": len(flagged),
            "under_review": len(under_review),
            "flagged_transactions": flagged,
            "risk_level": (
                "high" if under_review
                else "medium" if flagged
                else "low"
            ),
        }

    @staticmethod
    def calculate_loan(
        monthly_income: float,
        existing_monthly_debts: float,
        requested_amount: float,
        tenure_months: int,
        currency: str = "SGD",
    ) -> dict:
        """Simple loan eligibility calculator based on DSR (Debt Service Ratio)."""
        # Input validation
        if tenure_months <= 0:
            return {"error": "Tenure must be at least 1 month."}
        if monthly_income <= 0:
            return {"error": "Monthly income must be a positive value."}
        if requested_amount <= 0:
            return {"error": "Requested loan amount must be a positive value."}

        annual_rate = {
            "SGD": 0.0388,
            "MYR": 0.0450,
            "IDR": 0.0850,
            "THB": 0.0550,
        }.get(currency.upper(), 0.05)

        monthly_rate = annual_rate / 12
        # Standard amortisation formula
        if monthly_rate > 0:
            emi = (
                requested_amount
                * monthly_rate
                * (1 + monthly_rate) ** tenure_months
                / ((1 + monthly_rate) ** tenure_months - 1)
            )
        else:
            emi = requested_amount / tenure_months

        total_debt = existing_monthly_debts + emi
        dsr = total_debt / monthly_income if monthly_income > 0 else 1.0
        eligible = dsr <= 0.60  # 60 % DSR ceiling

        return {
            "eligible": eligible,
            "requested_amount": requested_amount,
            "currency": currency.upper(),
            "tenure_months": tenure_months,
            "annual_interest_rate": f"{annual_rate * 100:.2f}%",
            "estimated_monthly_payment": round(emi, 2),
            "debt_service_ratio": f"{dsr * 100:.1f}%",
            "max_dsr_allowed": "60%",
            "reason": (
                "Your DSR is within the acceptable range."
                if eligible
                else "Your debt-service ratio exceeds 60%. Consider a smaller amount or longer tenure."
            ),
        }

    @staticmethod
    def get_exchange_rate(
        from_currency: str,
        to_currency: str,
        amount: float = 1.0,
    ) -> dict:
        """Return an indicative FX rate (mock data with realistic mid-rates)."""
        # Mid-rates vs USD (indicative, May 2026-ish)
        usd_rates = {
            "USD": 1.0,
            "SGD": 1.33,
            "MYR": 4.42,
            "IDR": 15850.0,
            "THB": 34.5,
            "PHP": 55.8,
            "JPY": 150.2,
            "EUR": 0.92,
            "GBP": 0.79,
        }
        fc = from_currency.upper()
        tc = to_currency.upper()
        if fc not in usd_rates or tc not in usd_rates:
            return {"error": f"Unsupported currency pair {fc}/{tc}."}

        rate = usd_rates[fc] / usd_rates[tc] if usd_rates[tc] != 0 else 0
        # Invert: we want 1 from_currency = ? to_currency
        rate = usd_rates[tc] / usd_rates[fc]
        converted = round(amount * rate, 4)

        return {
            "from_currency": fc,
            "to_currency": tc,
            "rate": round(rate, 6),
            "amount": amount,
            "converted_amount": converted,
            "disclaimer": "Indicative rate only. Actual rate at time of transaction may differ.",
        }
