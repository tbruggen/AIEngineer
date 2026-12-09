# tests/test_textstats.py
from textstats import count_words, top_words, avg_len

def test_count_words_simple():
    assert count_words("one two three") == 3

def test_count_words_empty_string():
    assert count_words("") == 0

def test_count_words_german():
    assert count_words("Über den Wolken") == 3

def test_count_words_whitespace_only():
    assert count_words("   \n\t ") == 0

def test_top_words_lowercases_and_counts():
    assert top_words("Die die DIE wetter", n=2)[0] == ("die", 3)

def test_top_words_fewer_unique_than_n():
    result = top_words("ja ja nee", n=10)   # only 2 unique words
    assert len(result) == 2
    assert result[0] == ("ja", 2)

def test_avg_word_length_empty_list():
    words = []
    assert avg_len(words) == 0.0

def test_avg_word():
    words = ["ja", "nee"]
    assert avg_len(words) == 2.5

def test_avg_umlaut():
    words = {"nö", "noe"}
    assert avg_len(words) == 2.5
