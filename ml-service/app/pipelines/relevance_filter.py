import re
from typing import Any
from app.nlp.normalizer import normalize_text

RULE_FILTER_VERSION = "v1.2"

SUPPLY_CHAIN_KEYWORDS = {
    "logistics": [
        "logistics",
        "shipment",
        "shipping",
        "cargo",
        "freight",
        "container",
        "port",
        "warehouse",
        "transport",
        "carrier",
        "route",
        "terminal",
        "vessel",
        "export",
        "import",
        "dock",
        "trucking",
        "rail",
    ],
    "suppliers": [
        "supplier",
        "vendor",
        "manufacturer",
        "factory",
        "production",
        "assembly",
        "procurement",
        "plant",
    ],
    "disruptions": [
        "strike",
        "shutdown",
        "delay",
        "disruption",
        "blockade",
        "shortage",
        "congestion",
    ],
    "natural_disasters": [
        "earthquake",
        "flood",
        "hurricane",
        "cyclone",
        "storm",
        "wildfire",
        "drought",
        "tsunami",
    ],
    "geopolitical": [
        "sanction",
        "war",
        "conflict",
        "embargo",
        "protest",
        "military",
        "tariff",
    ],
    "industries": [
        "semiconductor",
        "automotive",
        "pharmaceutical",
        "electronics",
        "energy",
        "oil",
        "gas",
    ],
}

CRITICAL_KEYWORDS = {
    "earthquake",
    "hurricane",
    "war",
    "sanction",
    "strike",
    "blockade",
    "shutdown",
}

def is_supply_chain_relevant(title: str, content: str) -> dict[str, Any]:
    raw_text = f"{title or ''} {content or ''}".strip()
    normalized = normalize_text(raw_text)
    lemma_text = normalized["lemmatizedText"]

    matched = []

    for category, keywords in SUPPLY_CHAIN_KEYWORDS.items():
        for keyword in keywords:
            if re.search(rf"\b{re.escape(keyword)}\b", lemma_text):
                matched.append({
                    "category": category,
                    "keyword": keyword,
                    "matchSource": "lemma",
                })

    return {
        "version": RULE_FILTER_VERSION,
        "isRelevant": len(matched) > 0,
        "matched": matched,
        "score": len(matched),
        "isCritical": any(item["keyword"] in CRITICAL_KEYWORDS for item in matched),
        "filteredOutReason": None if matched else "no_supply_chain_keywords_matched",
        "normalization": {
            "method": normalized["method"],
            "lemmatizedText": lemma_text,
        },
    }