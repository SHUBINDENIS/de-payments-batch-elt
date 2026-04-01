import json
from datetime import date
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from de_payments_batch_elt.settings import BatchPipelineSettings


def _payments_file_path(settings: BatchPipelineSettings, execution_date: date) -> Path:
    return settings.data_dir / "sample" / "api" / f"payments_{execution_date.isoformat()}.json"


def load_payments_from_file(settings: BatchPipelineSettings, execution_date: date) -> list[dict[str, object]]:
    path = _payments_file_path(settings, execution_date)
    if not path.exists():
        raise FileNotFoundError(f"Missing source slice: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def fetch_payments_for_date(settings: BatchPipelineSettings, execution_date: date) -> list[dict[str, object]]:
    base_url = settings.payments_api_base_url.rstrip("/")
    if not base_url:
        return load_payments_from_file(settings, execution_date)

    request_url = f"{base_url}/payments?{urlencode({'date': execution_date.isoformat()})}"
    try:
        with urlopen(request_url, timeout=10) as response:  # noqa: S310
            payload = json.loads(response.read().decode("utf-8"))
        return payload["records"]
    except (KeyError, OSError, URLError, json.JSONDecodeError):
        return load_payments_from_file(settings, execution_date)
