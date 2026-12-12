"""Week 10 — Capstone: read -> validate -> calculate -> report.

Run from the code/ folder:
    python -m solutions.week10_pipeline data/prices_clean.csv
    python -m solutions.week10_pipeline data/prices_dirty.csv   # fails loudly
"""

from __future__ import annotations

import hashlib
import sys
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path

from . import week02_returns, week03_market_data, week04_statistics, week06_risk


class DataValidationError(Exception):
    def __init__(self, issues: list[week03_market_data.Issue]):
        self.issues = issues
        lines = [f"row {issue.row_number}: {issue.code} — {issue.message}" for issue in issues]
        super().__init__(f"{len(issues)} data issue(s):\n" + "\n".join(lines))


@dataclass(frozen=True)
class PipelineConfig:
    std_ddof: int = 0  # 0 = population, 1 = sample (lesson 4)


def run_pipeline(path: str | Path, config: PipelineConfig = PipelineConfig()) -> dict:
    """Return a report dict. Raises DataValidationError instead of dropping bad rows."""
    path = Path(path)
    rows = week03_market_data.read_csv(path)
    candles, issues = week03_market_data.validate_rows(rows)
    if issues:
        raise DataValidationError(issues)

    closes = [candle.close for candle in candles]
    returns = week02_returns.simple_returns(closes)
    mean_return, std_return = week04_statistics.describe(returns, ddof=config.std_ddof)

    return {
        "run_id": uuid.uuid4().hex,
        "input_file": path.name,
        "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "config": asdict(config),
        "rows": len(candles),
        "start": candles[0].timestamp.isoformat(),
        "end": candles[-1].timestamp.isoformat(),
        "total_return": week02_returns.cumulative_return(closes),
        "mean_return": mean_return,
        "std_return": std_return,
        "max_drawdown_close": week06_risk.max_drawdown(closes),
        "limitations": [
            "Synthetic educational data; not a trading signal or investment advice.",
            "Statistics are descriptive for this sample only and are not annualized.",
            "Max drawdown is measured on close prices, not on a strategy equity curve.",
        ],
    }


def render_report(report: dict) -> str:
    lines = [
        f"run_id        {report['run_id']}",
        f"input         {report['input_file']} (sha256 {report['input_sha256'][:12]}…)",
        f"config        {report['config']}",
        f"rows          {report['rows']}  [{report['start']} → {report['end']}]",
        f"total return  {report['total_return']:.2%}",
        f"mean return   {report['mean_return']:.4%} per bar",
        f"std return    {report['std_return']:.4%} per bar",
        f"max drawdown  {report['max_drawdown_close']:.2%} (close prices)",
        "limitations:",
        *[f"  - {item}" for item in report["limitations"]],
    ]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: python -m {__package__}.week10_pipeline <csv-path>", file=sys.stderr)
        return 2
    try:
        report = run_pipeline(argv[1])
    except DataValidationError as error:
        print(error, file=sys.stderr)
        return 1
    print(render_report(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
