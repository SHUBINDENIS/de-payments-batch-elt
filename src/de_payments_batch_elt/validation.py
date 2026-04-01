from datetime import datetime, timezone


ALLOWED_STATUSES = {"succeeded", "failed", "refunded"}
REQUIRED_FIELDS = {
    "payment_id",
    "payment_date",
    "customer_id",
    "merchant_id",
    "country_code",
    "currency",
    "amount",
    "fee_amount",
    "status",
    "payment_method",
    "created_at",
    "updated_at",
}


class PaymentValidationError(ValueError):
    """Raised when a payment batch does not satisfy the source contract."""


def _parse_timestamp(value: object, field_name: str) -> datetime:
    if not isinstance(value, str):
        raise PaymentValidationError(f"{field_name} must be an ISO-8601 string")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def validate_payment_records(records: list[dict[str, object]], execution_date: str) -> list[dict[str, object]]:
    if not records:
        raise PaymentValidationError("Payment slice is empty")

    normalized_records: list[dict[str, object]] = []
    errors: list[str] = []

    for index, record in enumerate(records):
        missing_fields = sorted(REQUIRED_FIELDS - record.keys())
        if missing_fields:
            errors.append(f"record {index} missing fields: {missing_fields}")
            continue

        status = str(record["status"]).strip().lower()
        if status not in ALLOWED_STATUSES:
            errors.append(f"record {index} has unsupported status: {status}")
            continue

        payment_date = str(record["payment_date"])
        if payment_date != execution_date:
            errors.append(
                f"record {index} payment_date={payment_date} does not match execution_date={execution_date}"
            )
            continue

        try:
            normalized_records.append(
                {
                    "payment_id": str(record["payment_id"]),
                    "payment_date": payment_date,
                    "customer_id": str(record["customer_id"]),
                    "merchant_id": str(record["merchant_id"]),
                    "country_code": str(record["country_code"]).upper(),
                    "currency": str(record["currency"]).upper(),
                    "amount": round(float(record["amount"]), 2),
                    "fee_amount": round(float(record["fee_amount"]), 2),
                    "status": status,
                    "payment_method": str(record["payment_method"]).lower(),
                    "created_at": _parse_timestamp(record["created_at"], "created_at"),
                    "updated_at": _parse_timestamp(record["updated_at"], "updated_at"),
                }
            )
        except (TypeError, ValueError, PaymentValidationError) as exc:
            errors.append(f"record {index} failed normalization: {exc}")

    if errors:
        raise PaymentValidationError("; ".join(errors))

    return normalized_records
