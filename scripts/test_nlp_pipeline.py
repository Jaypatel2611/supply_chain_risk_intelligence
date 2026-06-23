#!/usr/bin/env python3
"""
Quick smoke test for the FastAPI ML service.
Tests all endpoints with real example data and prints results.

Usage:
    python scripts/test_nlp_pipeline.py
    python scripts/test_nlp_pipeline.py --url http://localhost:8000
"""
import sys
import argparse
import requests
import json

def test_health(base_url: str) -> bool:
    print("\n── Health Check ──────────────────────────────")
    r = requests.get(f"{base_url}/health", timeout=10)
    data = r.json()
    print(json.dumps(data, indent=2))
    ok = data.get("status") == "ok"
    print("✅ PASS" if ok else "❌ FAIL")
    return ok


def test_classify(base_url: str) -> bool:
    print("\n── Classification ───────────────────────────")
    payload = {
        "text": "Flood warning issued for Surat GIDC industrial estate as river Tapi levels rise dangerously. Textile factories advised to suspend operations.",
        "title": "Flood warning Surat GIDC"
    }
    r = requests.post(f"{base_url}/classify", json=payload, timeout=15)
    data = r.json()
    print(json.dumps(data, indent=2))
    ok = data.get("isRelevant") is True and data.get("riskType") == "natural_disaster"
    print("✅ PASS" if ok else "❌ FAIL — expected isRelevant=True, riskType=natural_disaster")
    return ok


def test_ner(base_url: str) -> bool:
    print("\n── NER ──────────────────────────────────────")
    payload = {
        "text": "Workers at Tata Motors Pune plant begin indefinite strike over wage dispute in Maharashtra."
    }
    r = requests.post(f"{base_url}/ner", json=payload, timeout=15)
    data = r.json()
    print(json.dumps(data, indent=2))
    ok = "locations" in data and "organizations" in data
    print("✅ PASS" if ok else "❌ FAIL — missing locations or organizations")
    return ok


def test_embed(base_url: str) -> bool:
    print("\n── Embeddings ────────────────────────────────")
    payload = {
        "texts": [
            "Surat textile supplier cotton fabric Gujarat",
            "Automotive brake component manufacturer Pune Maharashtra"
        ]
    }
    r = requests.post(f"{base_url}/embed", json=payload, timeout=30)
    data = r.json()
    embeddings = data.get("embeddings", [])
    ok = len(embeddings) == 2 and len(embeddings[0]) == 384
    print(f"Got {len(embeddings)} embeddings, each dim={len(embeddings[0]) if embeddings else 0}")
    print("✅ PASS" if ok else "❌ FAIL — expected 2 embeddings of dim 384")
    return ok


def test_score(base_url: str) -> bool:
    print("\n── Risk Scoring ──────────────────────────────")
    payload = {
        "supplierId": "test-supplier-001",
        "location": {"city": "Surat", "state": "Gujarat", "country": "IN"},
        "performance": {
            "onTimeDeliveryRate": 0.76,
            "qualityRejectionRate": 0.031,
            "avgLeadTimeDays": 14,
            "totalPOs": 52
        },
        "newsEventCount": 2,
        "newsAvgSeverity": 72.0,
        "isSingleSource": True
    }
    r = requests.post(f"{base_url}/score", json=payload, timeout=15)
    data = r.json()
    print(json.dumps(data, indent=2))
    ok = 0 <= data.get("score", -1) <= 100 and "components" in data
    print("✅ PASS" if ok else "❌ FAIL — score out of range or missing components")
    return ok


def test_pipeline(base_url: str) -> bool:
    print("\n── Full Pipeline ─────────────────────────────")
    payload = {
        "url": "https://example.com/article/test-001",
        "title": "Cyclone warning for Gujarat coast: industrial zone on high alert",
        "content": "The Indian Meteorological Department has issued a cyclone warning for the Gujarat coast. Chemical plants and textile factories in the Surat GIDC have been put on high alert. River levels are rising rapidly.",
        "source": "Times of India",
        "publishedAt": "2025-06-22T04:00:00Z"
    }
    r = requests.post(f"{base_url}/pipeline/process-article", json=payload, timeout=30)
    data = r.json()
    print(f"Classification: {data.get('classification', {}).get('riskType')} (relevant={data.get('classification', {}).get('isRelevant')})")
    print(f"Entities: {len(data.get('entities', {}).get('locations', []))} locations, {len(data.get('entities', {}).get('industries', []))} industries")
    print(f"Embedding: {'present' if data.get('embedding') else 'absent'} (dim={len(data.get('embedding', []))})")
    ok = data.get("classification", {}).get("isRelevant") is True
    print("✅ PASS" if ok else "❌ FAIL — expected relevant article")
    return ok


def main():
    parser = argparse.ArgumentParser(description="Test the SCRIP ML service endpoints")
    parser.add_argument("--url", default="http://localhost:8000", help="ML service base URL")
    args = parser.parse_args()

    base_url = args.url.rstrip("/")
    print(f"Testing ML service at: {base_url}")

    results = [
        test_health(base_url),
        test_classify(base_url),
        test_ner(base_url),
        test_embed(base_url),
        test_score(base_url),
        test_pipeline(base_url),
    ]

    passed = sum(results)
    total = len(results)
    print(f"\n{'=' * 50}")
    print(f"Results: {passed}/{total} passed")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
