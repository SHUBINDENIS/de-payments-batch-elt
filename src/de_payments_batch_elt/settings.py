from dataclasses import dataclass
from pathlib import Path
import os


def _read_dotenv(dotenv_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not dotenv_path.exists():
        return values

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def _resolve_setting(name: str, dotenv_values: dict[str, str], default: str) -> str:
    return os.getenv(name) or dotenv_values.get(name) or default


@dataclass(frozen=True)
class BatchPipelineSettings:
    project_root: Path
    data_dir: Path
    sql_dir: Path
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    payments_api_base_url: str
    log_level: str
    dag_id: str = "payments_daily_elt"
    source_name: str = "mock_payments_api"

    @classmethod
    def from_env(cls) -> "BatchPipelineSettings":
        project_root = Path(__file__).resolve().parents[2]
        dotenv_values = _read_dotenv(project_root / ".env")
        return cls(
            project_root=project_root,
            data_dir=project_root / "data",
            sql_dir=project_root / "sql",
            db_host=_resolve_setting("PAYMENTS_DB_HOST", dotenv_values, "localhost"),
            db_port=int(_resolve_setting("PAYMENTS_DB_PORT", dotenv_values, "5432")),
            db_name=_resolve_setting("PAYMENTS_DB_NAME", dotenv_values, "payments"),
            db_user=_resolve_setting("PAYMENTS_DB_USER", dotenv_values, "postgres"),
            db_password=_resolve_setting("PAYMENTS_DB_PASSWORD", dotenv_values, "postgres"),
            payments_api_base_url=_resolve_setting("PAYMENTS_API_BASE_URL", dotenv_values, "http://localhost:8000"),
            log_level=_resolve_setting("LOG_LEVEL", dotenv_values, "INFO"),
        )

    @property
    def connection_dsn(self) -> str:
        return (
            f"host={self.db_host} "
            f"port={self.db_port} "
            f"dbname={self.db_name} "
            f"user={self.db_user} "
            f"password={self.db_password}"
        )
