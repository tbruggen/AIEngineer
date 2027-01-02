# tests/test_logstats.py
from dataclasses import FrozenInstanceError

import pytest

from logstats import LogEntry, ModelStats, filter_errors, main, print_summary, summarize_by_model, total_tokens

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


def test_filter_errors_accepts_list():
    info = LogEntry(ts='t', level='INFO', model='m', tokens_in=1, tokens_out=2, latency_ms=3)
    error = LogEntry(ts='t', level='ERROR', model='m', tokens_in=1, tokens_out=2, latency_ms=3)
    assert filter_errors([info, error]) == [error]


def test_summarize_by_model_accepts_list():
    entry = LogEntry(ts='t', level='ERROR', model='m', tokens_in=1, tokens_out=2, latency_ms=3)
    assert summarize_by_model([entry]) == {
        'm': ModelStats(model='m', entries=1, total_tokens_in=1, total_tokens_out=2, avg_latency_ms=3.0)
    }


def test_model_stats_frozen():
    stats = ModelStats(model='m', entries=1, total_tokens_in=1, total_tokens_out=2, avg_latency_ms=3.0)
    with pytest.raises(FrozenInstanceError):
        setattr(stats, 'entries', 99)


def test_print_summary_output(capsys):
    stats = {
        'a': ModelStats(model='a', entries=1, total_tokens_in=10, total_tokens_out=20, avg_latency_ms=100.0),
        'b': ModelStats(model='b', entries=2, total_tokens_in=5, total_tokens_out=5, avg_latency_ms=50.0),
    }
    print_summary(stats)
    assert capsys.readouterr().out == (
        'model                   entries       tok_in      tok_out     avg_latency_ms\n'
        'a                             1           10           20              100.0\n'
        'b                             2            5            5               50.0\n'
        'total: 3 entries, 40 tokens, 66.7 ms avg latency\n'
    )


def test_print_summary_empty(capsys):
    print_summary({})
    assert capsys.readouterr().out == 'total: 0 entries, 0 tokens, 0.0 ms avg latency\n'


def test_total_tokens():
    entries = [
        LogEntry(ts='t', level='INFO', model='a', tokens_in=1, tokens_out=2, latency_ms=3),
        LogEntry(ts='t', level='ERROR', model='b', tokens_in=10, tokens_out=20, latency_ms=30),
    ]
    assert total_tokens(entries) == 33


def test_total_tokens_empty():
    assert total_tokens([]) == 0


def test_main_missing_file_returns_error(tmp_path):
    assert main(str(tmp_path / "missing.json")) == 1


def test_main_directory_returns_error(tmp_path, capsys):
    assert main(str(tmp_path)) == 1
    captured = capsys.readouterr()
    assert "Error reading log file:" in captured.err
    assert str(tmp_path) in captured.err

