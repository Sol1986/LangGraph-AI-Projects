from customer_resolution.tools import (
    create_refund,
    get_billing_record,
    get_customer_record,
)


def test_get_customer_record_known():
    record = get_customer_record("cus_001")

    assert record is not None
    assert record["name"] == "Ada Lovelace"


def test_get_customer_record_unknown():
    assert get_customer_record("cus_999") is None


def test_get_billing_record_known():
    record = get_billing_record("cus_002")

    assert record is not None
    assert record["payment_id"] == "pay_002"
    assert record["duplicate_charge"] is True


def test_get_billing_record_unknown():
    assert get_billing_record("cus_999") is None


def test_create_refund_id_format():
    refund_id = create_refund(payment_id="pay_001", amount=29.00)

    assert refund_id == "refund_demo_pay_001_2900"


def test_create_refund_id_format_rounds_to_cents():
    refund_id = create_refund(payment_id="pay_002", amount=899.00)

    assert refund_id == "refund_demo_pay_002_89900"
