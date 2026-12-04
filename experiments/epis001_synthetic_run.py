#!/usr/bin/env python3
"""Run the preregistered synthetic EPIS-001 scenarios into local artifacts."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from chip4_elements.starkcore_epis.runner import run_scenario  # noqa: E402


def main() -> None:
    output = ROOT / "artifacts" / "epis-001"
    output.mkdir(parents=True, exist_ok=True)
    results = [
        run_scenario(101, "supported"),
        run_scenario(102, "contradicted"),
        run_scenario(103, "consensus_without_evidence"),
        run_scenario(104, "incomplete"),
        run_scenario(105, "supported", include_verifier=False),
        run_scenario(106, "supported", tamper_event=True),
    ]
    for index, result in enumerate(results, start=1):
        (output / f"run-{index:02d}.jsonl").write_text(
            "".join(
                json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n"
                for event in result["events"]
            ),
            encoding="utf-8",
        )
    summary = [
        {
            "seed": item["seed"],
            "scenario": item["scenario"],
            "validation_status": item["validation_status"],
            "outcome": item["outcome"],
            "authorization_status": item["authorization_status"],
            "chain_valid": item["chain_valid"],
            "ledger_hash": item["ledger_hash"],
        }
        for item in results
    ]
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
