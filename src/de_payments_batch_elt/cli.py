import argparse
from typing import Iterable

from de_payments_batch_elt.orchestration.pipeline import (
    inspect_table,
    run_pipeline_for_date,
    run_pipeline_for_range,
)
from de_payments_batch_elt.utils.dates import parse_iso_date


def _format_table(rows: list[dict[str, object]]) -> str:
    if not rows:
        return "No rows returned."

    columns = list(rows[0].keys())
    widths = {
        column: max(len(column), max(len(str(row[column])) for row in rows))
        for column in columns
    }
    header = " | ".join(column.ljust(widths[column]) for column in columns)
    separator = "-+-".join("-" * widths[column] for column in columns)
    body = [
        " | ".join(str(row[column]).ljust(widths[column]) for column in columns)
        for row in rows
    ]
    return "\n".join([header, separator, *body])


def _print_summaries(summaries: Iterable[object]) -> None:
    for summary in summaries:
        print(
            f"{summary.execution_date} "
            f"raw={summary.raw_rows} "
            f"staged={summary.staged_rows} "
            f"marts={summary.mart_rows}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Payments batch ELT CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run one execution date")
    run_parser.add_argument("--date", required=True, help="Execution date in YYYY-MM-DD format")

    backfill_parser = subparsers.add_parser("backfill", help="Run an inclusive date range")
    backfill_parser.add_argument("--start-date", required=True, help="Start date in YYYY-MM-DD format")
    backfill_parser.add_argument("--end-date", required=True, help="End date in YYYY-MM-DD format")

    inspect_parser = subparsers.add_parser("inspect", help="Inspect a result table")
    inspect_parser.add_argument("--table", required=True, help="Table name")
    inspect_parser.add_argument("--limit", type=int, default=20, help="Row limit")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "run":
        summary = run_pipeline_for_date(parse_iso_date(args.date))
        _print_summaries([summary])
        return

    if args.command == "backfill":
        summaries = run_pipeline_for_range(
            parse_iso_date(args.start_date),
            parse_iso_date(args.end_date),
        )
        _print_summaries(summaries)
        return

    if args.command == "inspect":
        rows = inspect_table(args.table, args.limit)
        print(_format_table(rows))
        return

    parser.error(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    main()
