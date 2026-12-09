# Week 1: textstats.py

A command-line tool that reads a UTF-8 text file and prints statistics: number of lines, words, average word length and the top-N most frequent words (punctuation stripped, case-insensitive).

## Usage

```
python textstats.py <file> [-n TOP]
```

Example with `ger.txt`:

```
Lines: 1
Words: 105
Avg word length: 5.7
Top 5 words
die (9x)
den (6x)
der (4x)
über (3x)
auf (3x)
```

Invalid input is handled at the boundary: a missing file or `--top < 1` exits with code 2 and a clean error message instead of a traceback.

## Tests

```
pytest -v
```

Unit tests live in `tests/`; imports are configured via `pyproject.toml`.
