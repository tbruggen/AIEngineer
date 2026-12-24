# logstats.py — starter skeleton
import json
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
    def parse_file(cls, filename: str) -> list["LogEntry"]:
        """Parse a log file into a list of LogEntry objects, skipping malformed lines."""
        entries = []
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                entry = cls.parse_line(line)
                if entry is not None:
                    entries.append(entry)
        return entries

    def __post_init__(self) -> None:
        for field in ("ts", "level", "model"):
            value = getattr(self, field)
            if not isinstance(value, str):
                raise TypeError(f"{field} must be str, got {type(value).__name__}")
        for field in ("tokens_in", "tokens_out", "latency_ms"):
            value = getattr(self, field)
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{field} must be int, got {type(value).__name__}")