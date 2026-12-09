# textstats.py — starter skeleton
from pathlib import Path
import re
from collections import Counter
import string

def count_words(text: str) -> int:
    """Return the number of whitespace-separated words."""
    return len(text.split())

def top_words(text: str, n: int = 5) -> list[tuple[str, int]]:
    """Return the n most frequent words, lowercase, as (word, count) pairs."""   
    words = [w.strip(string.punctuation).lower() for w in text.split()]
    words = [w for w in words if w]          # drop empties
    counts = Counter(words)
    return counts.most_common(n)

def avg_len(words: list[str]) -> float:
    if(words):
        return sum(len(w) for w in words) / len(words)
    return 0.0 

def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Text file statistics")
    parser.add_argument("path", type=Path, help="Path to file to parse")
    parser.add_argument("-n", "--top", type=int, default=5,
        help="how many top words to show (default: 5)")

    args = parser.parse_args()
    if args.top < 1:
        parser.error("-n/--top must be at least 1")

    try:
        text = args.path.read_text(encoding="utf-8")
    except FileNotFoundError:
        parser.error(f"file not found: {args.path}") 

    words = text.split()
    line_count = sum(1 for _ in text.splitlines())

    print(f"Lines: {line_count}")
    print(f"Words: {count_words(text)}")
    print(f"Avg word length: {avg_len(words)}")
    print(f"Top {args.top} words")
    tw = top_words(text, args.top)
    for w, c in tw:
        print(f"{w} ({c}x)")
    

if __name__ == "__main__":
    main()