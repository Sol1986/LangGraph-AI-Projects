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
    return CUSTOMER_RECORDS.get(customer_id)


def get_billing_record(customer_id: str) -> BillingRecord | None:
    return BILLING_RECORDS.get(customer_id)


def create_refund(payment_id: str, amount: float) -> str:
    amount_in_cents = int(amount * 100)

    return f"refund_demo_{payment_id}_{amount_in_cents}"