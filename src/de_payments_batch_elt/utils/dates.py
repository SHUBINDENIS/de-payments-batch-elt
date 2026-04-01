from datetime import date, timedelta


def parse_iso_date(raw_value: str) -> date:
    return date.fromisoformat(raw_value)


def daterange(start_date: date, end_date: date) -> list[date]:
    if end_date < start_date:
        raise ValueError("end_date must be greater than or equal to start_date")

    days = (end_date - start_date).days
    return [start_date + timedelta(days=offset) for offset in range(days + 1)]
