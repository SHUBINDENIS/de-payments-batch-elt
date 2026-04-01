from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from de_payments_batch_elt.settings import BatchPipelineSettings


def _import_psycopg() -> object:
    try:
        import psycopg  # type: ignore[import-not-found]
    except ModuleNotFoundError as exc:  # pragma: no cover - depends on runtime env
        raise RuntimeError(
            "psycopg is required for database execution. Install the package with "
            '`python -m pip install -e ".[dev]"` or run through Docker Compose.'
        ) from exc
    return psycopg


@contextmanager
def connect(settings: BatchPipelineSettings) -> Iterator[object]:
    psycopg = _import_psycopg()
    connection = psycopg.connect(settings.connection_dsn)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def execute_sql(conn: object, sql: str, params: tuple[object, ...] | None = None) -> None:
    with conn.cursor() as cursor:
        cursor.execute(sql, params or ())


def execute_sql_files(conn: object, paths: list[Path]) -> None:
    for path in paths:
        execute_sql(conn, path.read_text(encoding="utf-8"))


def fetch_value(
    conn: object,
    sql: str,
    params: tuple[object, ...] | None = None,
) -> object:
    with conn.cursor() as cursor:
        cursor.execute(sql, params or ())
        row = cursor.fetchone()
        if row is None:
            return 0
        return row[0]


def fetch_rows(
    conn: object,
    sql: str,
    params: tuple[object, ...] | None = None,
) -> list[dict[str, object]]:
    with conn.cursor() as cursor:
        cursor.execute(sql, params or ())
        description = cursor.description or []
        columns = [column.name if hasattr(column, "name") else column[0] for column in description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
