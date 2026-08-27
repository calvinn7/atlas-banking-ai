"""LangChain tools that the banking agent can invoke."""

from langchain_core.tools import tool

from services.banking_service import BankingService
from services.rag_service import RAGService


@tool
def list_demo_accounts() -> list[dict]:
    """List all available demo bank accounts.
    Use this when the user hasn't selected an account yet
    or wants to see which accounts are available for the demo.
    """
    return BankingService.list_accounts()


@tool
def get_account_balance(account_id: str) -> dict:
    """Get the current balance and account details for a given account ID.
    Use this when the user asks about their balance, available funds,
    or account status.

    Args:
        account_id: The account ID, e.g. "ACC-SG-10042"
    """
    result = BankingService.get_balance(account_id)
    if result is None:
        return {"error": f"Account {account_id} not found."}
    return result


@tool
def get_transaction_history(
    account_id: str,
    days: int = 30,
    limit: int = 10,
    category: str = "",
) -> list[dict]:
    """Get recent transactions for an account.
    Use this when the user asks about recent spending, transactions,
    or wants to review their account activity.

    Args:
        account_id: The account ID, e.g. "ACC-SG-10042"
        days: Number of days to look back (default 30)
        limit: Maximum transactions to return (default 10)
        category: Optional filter — one of: transfer, food, income,
                  groceries, entertainment, withdrawal, shopping,
                  international_transfer, ewallet, investment, transport
    """
    if BankingService.get_account(account_id) is None:
        return {"error": f"Account {account_id} not found."}
    cat = category if category else None
    return BankingService.get_transactions(account_id, days, limit, cat)


@tool
def check_fraud_alerts(account_id: str) -> dict:
    """Check for suspicious or flagged transactions on an account.
    Use this when the user asks about fraud, suspicious activity,
    unauthorized transactions, or security concerns.

    Args:
        account_id: The account ID, e.g. "ACC-SG-10042"
    """
    if BankingService.get_account(account_id) is None:
        return {"error": f"Account {account_id} not found."}
    return BankingService.check_fraud_alerts(account_id)


@tool
def calculate_loan_eligibility(
    monthly_income: float,
    existing_monthly_debts: float,
    requested_amount: float,
    tenure_months: int,
    currency: str = "SGD",
) -> dict:
    """Calculate loan eligibility based on debt-service ratio.
    Use this when the user asks about loan applications, how much
    they can borrow, or monthly payment estimates.

    Args:
        monthly_income: Gross monthly income
        existing_monthly_debts: Total existing monthly debt payments
        requested_amount: Desired loan amount
        tenure_months: Loan tenure in months (e.g. 60 for 5 years)
        currency: Currency code — SGD, MYR, IDR, or THB
    """
    if tenure_months <= 0:
        return {"error": "Loan tenure must be at least 1 month."}
    if monthly_income <= 0:
        return {"error": "Monthly income must be a positive value."}
    if requested_amount <= 0:
        return {"error": "Requested amount must be a positive value."}
    return BankingService.calculate_loan(
        monthly_income, existing_monthly_debts,
        requested_amount, tenure_months, currency,
    )


@tool
def get_exchange_rate(
    from_currency: str,
    to_currency: str,
    amount: float = 1.0,
) -> dict:
    """Get the indicative exchange rate between two currencies.
    Use this when the user asks about currency conversion,
    exchange rates, or how much money they'd receive in another currency.

    Args:
        from_currency: Source currency code (e.g. "SGD")
        to_currency: Target currency code (e.g. "MYR")
        amount: Amount to convert (default 1.0)
    """
    return BankingService.get_exchange_rate(from_currency, to_currency, amount)


@tool
def search_banking_faq(query: str) -> list[dict]:
    """Search the bank's FAQ and policy knowledge base.
    Use this when the user asks general banking questions like
    how to open an account, card benefits, transfer limits,
    digital banking features, or any policy-related enquiry.

    Args:
        query: The user's question in natural language
    """
    return RAGService.search(query, limit=3)


# All tools in a list for the agent graph
ALL_TOOLS = [
    list_demo_accounts,
    get_account_balance,
    get_transaction_history,
    check_fraud_alerts,
    calculate_loan_eligibility,
    get_exchange_rate,
    search_banking_faq,
]
