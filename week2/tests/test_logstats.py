# tests/test_logstats.py
from logstats import LogEntry

def test_parse_line_valid():
    line = '{"ts": "2026-12-12T09:01:22Z", "level": "INFO", "model": "mistral-large", "tokens_in": 210, "tokens_out": 540, "latency_ms": 812}'
    entry = LogEntry.parse_line(line)
    assert entry == LogEntry(
        ts="2026-12-12T09:01:22Z",
        level="INFO",
        model="mistral-large",
        tokens_in=210,
        tokens_out=540,
        latency_ms=812,
    )

def test_parse_line_invalid_json_returns_none():
    assert LogEntry.parse_line("this is not json") is None
    assert LogEntry.parse_line("") is None
    assert LogEntry.parse_line(" ") is None

def test_parse_line_missing_field_returns_none():
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "level": "INFO", "model": "mistral-large", "tokens_in": 210, "tokens_out": 540}') is None
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "level": "INFO", "model": "mistral-large", "tokens_in": 210, "latency_ms": 812}') is None
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "level": "INFO", "model": "mistral-large", "tokens_out": 540, "latency_ms": 812}') is None
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "level": "INFO", "tokens_in": 210, "tokens_out": 540, "latency_ms": 812}') is None
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "model": "mistral-large", "tokens_in": 210, "tokens_out": 540, "latency_ms": 812}') is None
    assert LogEntry.parse_line('{"level": "INFO", "model": "mistral-large", "tokens_in": 210, "tokens_out": 540, "latency_ms": 812}') is None

def test_value_type_mismatch_returns_none():    
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "level": 1, "model": "mistral-large", "tokens_in": 210, "tokens_out": 540, "latency_ms": 812}') is None
    assert LogEntry.parse_line('{"ts": "2026-12-12T09:01:22Z", "level": "INFO", "model": "mistral-large", "tokens_in": True, "tokens_out": 540, "latency_ms": 812}') is None



def test_parse_example_json():
    assert len(list(LogEntry.parse_file("models.json"))) == 6

