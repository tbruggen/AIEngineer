# logstats.py — starter skeleton
import argparse
import json
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import reduce
import sys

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

@dataclass(frozen=True)
class ModelStats:
    model: str
    entries: int
    total_tokens_in: int
    total_tokens_out: int
    avg_latency_ms: float


def filter_errors(entries: Iterable[LogEntry]) -> list[LogEntry]:
    """Return only the entries with level "ERROR"."""
    return [entry for entry in entries if entry.level == "ERROR"]
               
       
def total_tokens(entries: Iterable[LogEntry]) -> int:
    """Return the total number of tokens (in + out) across all entries."""
    return sum(entry.tokens_in + entry.tokens_out for entry in entries)


def summarize_by_model(entries: Iterable[LogEntry]) -> dict[str, ModelStats]:
    """Return a dictionary mapping model names to ModelStats.

    This implementation uses list comprehensions and is less memory-efficient.
    """
    entries = list(entries)
    models = {entry.model for entry in entries}
    grouped = {m: [e for e in entries if e.model == m] for m in models}
    return {
        model: ModelStats(
            model=model,
            entries=len(group),
            total_tokens_in=sum(entry.tokens_in for entry in group),
            total_tokens_out=sum(entry.tokens_out for entry in group),
            avg_latency_ms=sum(entry.latency_ms for entry in group) / len(group),
        )
        for model, group in grouped.items()
    }

def summarize_by_model_streaming(entries: Iterable[LogEntry]) -> dict[str, ModelStats]:
    """Return a dictionary mapping model names to ModelStats.

    Streams entries through reduce; only per-model totals are kept in memory.
    """
    def accumulate(
        totals: dict[str, tuple[int, int, int, int]], entry: LogEntry
    ) -> dict[str, tuple[int, int, int, int]]:
        count, tok_in, tok_out, latency = totals.get(entry.model, (0, 0, 0, 0))
        totals[entry.model] = (
            count + 1,
            tok_in + entry.tokens_in,
            tok_out + entry.tokens_out,
            latency + entry.latency_ms,
        )
        return totals

    def to_stats(item: tuple[str, tuple[int, int, int, int]]) -> tuple[str, ModelStats]:
        model, (count, tok_in, tok_out, latency) = item
        return model, ModelStats(
            model=model,
            entries=count,
            total_tokens_in=tok_in,
            total_tokens_out=tok_out,
            avg_latency_ms=latency / count,
        )

    totals = reduce(accumulate, entries, {})
    return dict(map(to_stats, totals.items()))

def print_summary(stats: dict[str, ModelStats]) -> None:
    """Print a summary of ModelStats, sorted by total tokens descending."""
    entries_total = sum(s.entries for s in stats.values())
    tokens_total = sum(s.total_tokens_in + s.total_tokens_out for s in stats.values())
    latency_total = sum(s.avg_latency_ms * s.entries for s in stats.values())
    avg_latency = latency_total / entries_total if entries_total else 0.0

    if stats:
        print(f"{'model':<20} {'entries':>10} {'tok_in':>12} {'tok_out':>12} {'avg_latency_ms':>18}")
        
        for model_stats in sorted(
            stats.values(),
            key=lambda s: (-(s.total_tokens_in + s.total_tokens_out), s.model),
        ):
            print(f"{model_stats.model:<20} {model_stats.entries:>10} {model_stats.total_tokens_in:>12} {model_stats.total_tokens_out:>12} {model_stats.avg_latency_ms:>18.1f}")

    print(f"total: {entries_total} entries, {tokens_total} tokens, {avg_latency:.1f} ms avg latency")



def main(path: str, level: str | None = None, model: str | None = None) -> int:
    
    """Aggregate a JSON-lines log file per model: entries, tokens, avg latency.

    Optionally keep only entries matching the given level and/or model.

    Returns 0 on success, 1 if the file cannot be read.
    """
    entries = LogEntry.parse_file(path)
    if level is not None:
        entries = (entry for entry in entries if entry.level == level)
    if model is not None:
        entries = (entry for entry in entries if entry.model == model)

    try:
        stats = summarize_by_model(entries)
    except OSError as e:
        print(f"Error reading log file: {e}", file=sys.stderr)
        return 1

    print_summary(stats)

    return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Aggregate a JSON-lines log file into a per-model stats table."
    )
    parser.add_argument("path", help="path to the JSON-lines log file")
    parser.add_argument("--level", help="only include entries with this level (e.g. INFO)")
    parser.add_argument("--model", help="only include entries for this model (e.g. mistral-large)")
    args = parser.parse_args()
    sys.exit(main(args.path, level=args.level, model=args.model))