"""Simulated customer and billing data lookups.

Stands in for real backend/CRM and payments API calls so the graph has
something concrete to investigate without needing external services.
"""

from customer_resolution.state import BillingRecord, CustomerRecord

CUSTOMER_RECORDS: dict[str, CustomerRecord] = {
    "cus_001": {
        "name": "Ada Lovelace",
        "plan": "starter",
        "account_status": "active",
    },
    "cus_002": {
        "name": "Grace Hopper",
        "plan": "enterprise",
        "account_status": "active",
    },
    "cus_003": {
        "name": "Katherine Johnson",
        "plan": "starter",
        "account_status": "active",
    },
}


BILLING_RECORDS: dict[str, BillingRecord] = {
    "cus_001": {
        "payment_id": "pay_001",
        "amount": 29.00,
        "currency": "USD",
        "duplicate_charge": True,
    },
    "cus_002": {
        "payment_id": "pay_002",
        "amount": 899.00,
        "currency": "USD",
        "duplicate_charge": True,
    },
    "cus_003": {
        "payment_id": "pay_003",
        "amount": 49.00,
        "currency": "USD",
        "duplicate_charge": False,
    },
}


def get_customer_record(customer_id: str) -> CustomerRecord | None:
    """Look up a customer's account details, or None if the ID is unknown."""
    return CUSTOMER_RECORDS.get(customer_id)


def get_billing_record(customer_id: str) -> BillingRecord | None:
    """Look up a customer's payment evidence, or None if the ID is unknown."""
    return BILLING_RECORDS.get(customer_id)


def create_refund(payment_id: str, amount: float) -> str:
    """Simulate issuing a refund and return a fake refund ID.

    In production this would call a real payments API (e.g. Stripe) and
    return its refund ID instead of a demo string.
    """
    amount_in_cents = int(amount * 100)

    return f"refund_demo_{payment_id}_{amount_in_cents}"
