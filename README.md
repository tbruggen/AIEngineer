# AIEngineer

One small project per week on my way from senior C++/embedded engineer to AI engineer: from Python foundations through RAG, agents and evals to a local LLM assistant on the Raspberry Pi.

## Structure

| Folder | Week | Project |
| --- | --- | --- |
| [`week1/`](./week1) | 1 | `textstats.py`, a UTF-8 text statistics CLI (Python, argparse, pytest) |

## How to run a week's project

Each week folder is self-contained and uses its own virtual environment:

```bat
cd week1
python -m venv .venv
.venv\Scripts\activate (Windows)
source .venv/bin/activate (Linux)
pip install pytest
python textstats.py ger.txt -n 5
pytest -v
```
