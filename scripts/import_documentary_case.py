#!/usr/bin/env python3
"""Run the documentary import adapter against a JSON package."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from chip4_elements.documentary_adapter import (  # noqa: E402
    DocumentaryEventLedger,
    import_documentary_case,
)
from chip4_elements.persistent_ledger import SQLiteDocumentaryEventLedger  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSON package path")
    parser.add_argument("--report", help="Optional report output path")
    parser.add_argument("--ledger", help="Optional SQLite path for durable EventLedger storage")
    args = parser.parse_args()

    ledger = SQLiteDocumentaryEventLedger(args.ledger) if args.ledger else DocumentaryEventLedger()
    raw = Path(args.input).read_text(encoding="utf-8")
    report = import_documentary_case(raw, ledger)
    output = {
        "report": report.as_dict(),
        "ledger_events": list(ledger.events),
        "ledger_storage": "SQLITE_DURABLE" if args.ledger else "IN_MEMORY",
        "warning": "VALID means package preflight passed; it does not validate claims or authorize actions.",
    }
    rendered = json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2)
    if args.report:
        Path(args.report).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report.execution_status == "VALID" else 2


if __name__ == "__main__":
    raise SystemExit(main())
