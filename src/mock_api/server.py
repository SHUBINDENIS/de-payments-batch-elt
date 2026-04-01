from pathlib import Path
import json
import os

from fastapi import FastAPI, HTTPException


app = FastAPI(title="mock-payments-api", version="0.1.0")


def _data_dir() -> Path:
    custom_dir = os.getenv("PAYMENTS_DATA_DIR")
    if custom_dir:
        return Path(custom_dir)
    return Path(__file__).resolve().parents[2] / "data" / "sample" / "api"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/payments")
def payments(date: str) -> dict[str, object]:
    path = _data_dir() / f"payments_{date}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Slice not found for {date}")
    return {
        "execution_date": date,
        "records": json.loads(path.read_text(encoding="utf-8")),
    }
