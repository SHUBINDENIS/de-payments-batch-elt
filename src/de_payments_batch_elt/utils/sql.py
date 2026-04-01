from datetime import date
from pathlib import Path


def render_sql(path: Path, execution_date: date | None = None) -> str:
    sql = path.read_text(encoding="utf-8")
    if execution_date is not None:
        sql = sql.replace("__EXECUTION_DATE__", execution_date.isoformat())
    return sql
