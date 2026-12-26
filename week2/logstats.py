# logstats.py — starter skeleton
import argparse
import json
from collections.abc import Iterator
from dataclasses import dataclass

@dataclass(frozen=True)
class LogEntry:
    ts: str          # ISO-8601 timestamp, keep as string this week (no datetime parsing yet)
    level: str       # "INFO" | "WARNING" | "ERROR"
    model: str       # e.g. "mistral-large"
    tokens_in: int
    tokens_out: int
    latency_ms: int

    @classmethod
    def parse_line(cls, line: str) -> "LogEntry | None":
        """Parse one JSON log line into a LogEntry; return None if malformed."""
        try:
            data = json.loads(line)
            return cls(
                ts=data["ts"],
                level=data["level"],
                model=data["model"],
                tokens_in=int(data["tokens_in"]),
                tokens_out=int(data["tokens_out"]),
                latency_ms=int(data["latency_ms"]),
            )
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            return None

    
    @classmethod
    def parse_file(cls, path: str) -> Iterator["LogEntry"]:
        """Yield LogEntry objects from a JSON-lines file, skipping malformed lines."""
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                entry = cls.parse_line(line)
                if entry is not None:
                    yield entry

    def __post_init__(self) -> None:
        for field in ("ts", "level", "model"):
            value = getattr(self, field)
            if not isinstance(value, str):
                raise TypeError(f"{field} must be str, got {type(value).__name__}")
        for field in ("tokens_in", "tokens_out", "latency_ms"):
            value = getattr(self, field)
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{field} must be int, got {type(value).__name__}")


def main(path: str, level: str | None = None, model: str | None = None) -> None:
    """Aggregate a JSON-lines log file per model: entries, tokens, avg latency.

    Optionally keep only entries matching the given level and/or model.
    """
    stats: dict[str, dict[str, int]] = {}

    for entry in LogEntry.parse_file(path):
        if level is not None and entry.level != level:
            continue
        if model is not None and entry.model != model:
            continue
        agg = stats.setdefault(
            entry.model, {"entries": 0, "tok_in": 0, "tok_out": 0, "latency_sum": 0}
        )
        agg["entries"] += 1
        agg["tok_in"] += entry.tokens_in
        agg["tok_out"] += entry.tokens_out
        agg["latency_sum"] += entry.latency_ms

    headers = ("model", "entries", "tok_in", "tok_out", "avg_latency_ms")
    rows = [
        (
            name,
            str(agg["entries"]),
            str(agg["tok_in"]),
            str(agg["tok_out"]),
            f"{agg['latency_sum'] / agg['entries']:.1f}",
        )
        for name, agg in sorted(
            stats.items(),
            key=lambda item: (-(item[1]["tok_in"] + item[1]["tok_out"]), item[0]),
        )
    ]

    if not rows:
        print("no matching entries")
        return

    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def format_row(cells: tuple[str, ...]) -> str:
        return "  ".join(
            cell.ljust(widths[i]) if i == 0 else cell.rjust(widths[i])
            for i, cell in enumerate(cells)
        )

    print(format_row(headers))
    for row in rows:
        print(format_row(row))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Aggregate a JSON-lines log file into a per-model stats table."
    )
    parser.add_argument("path", help="path to the JSON-lines log file")
    parser.add_argument("--level", help="only include entries with this level (e.g. INFO)")
    parser.add_argument("--model", help="only include entries for this model (e.g. mistral-large)")
    args = parser.parse_args()
    main(args.path, level=args.level, model=args.model)