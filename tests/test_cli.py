from de_payments_batch_elt.cli import build_parser


def test_run_command_parses_execution_date() -> None:
    parser = build_parser()
    args = parser.parse_args(["run", "--date", "2026-01-02"])

    assert args.command == "run"
    assert args.date == "2026-01-02"


def test_backfill_command_parses_date_range() -> None:
    parser = build_parser()
    args = parser.parse_args(["backfill", "--start-date", "2026-01-01", "--end-date", "2026-01-03"])

    assert args.command == "backfill"
    assert args.start_date == "2026-01-01"
    assert args.end_date == "2026-01-03"


def test_inspect_command_defaults_limit() -> None:
    parser = build_parser()
    args = parser.parse_args(["inspect", "--table", "mart_daily_payments"])

    assert args.command == "inspect"
    assert args.table == "mart_daily_payments"
    assert args.limit == 20
