import sys
from pathlib import Path

# Ensure `app` is importable whether this file is run directly with
# `python test_normalizer.py` or via `pytest` from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.nlp.normalizer import normalize_text

def test_lemmatization_routes_to_route():
    result = normalize_text("Shipping routes were disrupted")
    assert "route" in result["lemmatizedText"].split()

def test_lemmatization_delays_to_delay():
    result = normalize_text("Port delays are increasing")
    assert "delay" in result["lemmatizedText"].split()

def test_lemmatization_imports_to_import():
    result = normalize_text("Imports are slowing")
    assert "import" in result["lemmatizedText"].split()

def test_original_text_is_preserved():
    text = "Shipping routes were disrupted"
    result = normalize_text(text)
    assert result["originalText"] == text