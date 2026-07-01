import sys
from pathlib import Path

# Ensure `app` is importable whether this file is run directly with
# `python test_relevance_filter.py` or via `pytest` from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.pipelines.relevance_filter import (
    RULE_FILTER_VERSION,
    is_supply_chain_relevant,
)

def test_plural_routes_now_match_route():
    result = is_supply_chain_relevant(
        "Shipping routes under pressure",
        "Major routes face disruption",
    )

    assert result["isRelevant"] is True
    assert result["version"] == RULE_FILTER_VERSION
    assert {
        "category": "logistics",
        "keyword": "route",
        "matchSource": "lemma",
    } in result["matched"]

def test_plural_delays_now_match_delay():
    result = is_supply_chain_relevant(
        "Port delays increasing",
        "Container delays continue this week",
    )

    assert result["isRelevant"] is True
    assert {
        "category": "disruptions",
        "keyword": "delay",
        "matchSource": "lemma",
    } in result["matched"]

def test_negative_important_still_does_not_match_port():
    result = is_supply_chain_relevant(
        "This is important",
        "Important economic speech today",
    )

    assert result["isRelevant"] is False

def test_negative_hardware_still_does_not_match_war():
    result = is_supply_chain_relevant(
        "New hardware launch announced",
        "New hardware launch announced",
    )

    assert result["isRelevant"] is False