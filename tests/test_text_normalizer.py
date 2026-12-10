"""Tests for notebook_scripts/1_data_preprocessing/3_text_normalizer.py.

The script's file name starts with a digit, so it is loaded with importlib.
All test strings are made up for these tests; none come from the news data.
"""
import importlib.util
from pathlib import Path

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "notebook_scripts" / "1_data_preprocessing" / "3_text_normalizer.py"
spec = importlib.util.spec_from_file_location("text_normalizer", SCRIPT)
tn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tn)

# How UTF-8 punctuation looks after it was wrongly read as Windows-1252.
EN_DASH_MOJIBAKE = "–".encode("utf-8").decode("cp1252")   # "â€“"
RIGHT_QUOTE_MOJIBAKE = "’".encode("utf-8").decode("cp1252")  # "â€™"
LEFT_DQUOTE_MOJIBAKE = "“".encode("utf-8").decode("cp1252")  # "â€œ"


def test_en_dash_mojibake_becomes_hyphen():
    # Before the fix the shorter key "â€" was replaced first, so a broken
    # en dash in a score such as "3â€“1" turned into a double quote: '3" 1'.
    assert tn.basic_text_cleaning(f"won 3{EN_DASH_MOJIBAKE}1") == "won 3-1"


def test_apostrophe_and_quote_mojibake_are_repaired():
    text = f"{LEFT_DQUOTE_MOJIBAKE}It{RIGHT_QUOTE_MOJIBAKE}s close"
    assert tn.basic_text_cleaning(text) == "\"It's close"


def test_empty_and_missing_text_give_empty_string():
    assert tn.basic_text_cleaning("") == ""
    assert tn.basic_text_cleaning(None) == ""


def test_spaced_and_float_years_are_repaired():
    df = pd.DataFrame({"year": ["20 02", "200 3", "2008.0", "2021", "n/a"]})
    out = tn.normalize_years(df)["year_normalized"].tolist()
    assert out[:4] == [2002, 2003, 2008, 2021]
    assert pd.isna(out[4])


def test_publication_names_drop_place_and_edition():
    df = pd.DataFrame({"publication_name": [
        "The Washington Post; Washington, D.C.",
        "Newsday, Combined editions; Long Island, N.Y.",
    ]})
    out = tn.normalize_publication_names(df)["publication_normalized"].tolist()
    assert out == ["Washington Post", "Newsday"]


def test_advanced_normalization_expands_contractions_and_drops_stopwords():
    out = tn.advanced_text_normalization("They can't stop the Tar Heels", remove_stopwords=True)
    assert out == "cannot stop tar heels"
