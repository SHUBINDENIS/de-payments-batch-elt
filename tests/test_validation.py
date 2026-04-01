from copy import deepcopy

import pytest

from de_payments_batch_elt.validation import PaymentValidationError, validate_payment_records


def _base_record() -> dict[str, object]:
    return {
        "payment_id": "pmt_9999",
        "payment_date": "2026-01-01",
        "customer_id": "cust_001",
        "merchant_id": "mrc_001",
        "country_code": "nl",
        "currency": "eur",
        "amount": 42.5,
        "fee_amount": 0.63,
        "status": "succeeded",
        "payment_method": "card",
        "created_at": "2026-01-01T08:00:00Z",
        "updated_at": "2026-01-01T08:00:00Z",
    }


def test_validate_payment_records_normalizes_fields() -> None:
    normalized = validate_payment_records([_base_record()], "2026-01-01")
    assert normalized[0]["country_code"] == "NL"
    assert normalized[0]["currency"] == "EUR"
    assert normalized[0]["payment_method"] == "card"


def test_validate_payment_records_rejects_wrong_partition() -> None:
    bad_record = deepcopy(_base_record())
    bad_record["payment_date"] = "2026-01-02"

    with pytest.raises(PaymentValidationError):
        validate_payment_records([bad_record], "2026-01-01")


def test_validate_payment_records_rejects_unknown_status() -> None:
    bad_record = deepcopy(_base_record())
    bad_record["status"] = "processing"

    with pytest.raises(PaymentValidationError):
        validate_payment_records([bad_record], "2026-01-01")
