import json
import sys
from pathlib import Path

# Dynamic Pathing
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = PROJECT_ROOT / "datasets" / "processed" / "labeling_batch_source.json"
OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "labeled_batch1.json"

def main():
    print(f"Loading articles from: {SOURCE_FILE}")
    if not SOURCE_FILE.exists():
        print("❌ Error: labeling_batch_source.json not found. Please run export_articles.py first.")
        return

    with open(SOURCE_FILE, "r", encoding="utf-8") as f:
        articles = json.load(f)

    # Sort by the flattened rule_filter_score to get a mix of high and low relevance
    articles.sort(key=lambda a: a.get("rule_filter_score", 0), reverse=True)

    # Sample 100: 50 likely-relevant (top) + 50 likely-not (bottom)
    # If we have less than 100, just take what we have
    sample_size = min(100, len(articles))
    half = sample_size // 2
    sample = articles[:half] + articles[-half:] 

    labeled = []
    print(f"Starting labeling for {sample_size} articles. Type 'exit' at any prompt to save and quit.\n")

    for i, a in enumerate(sample):
        print(f"\n--- [{i+1}/{sample_size}] ---")
        print(f"Title: {a.get('title', 'No Title')}")
        print(f"Content: {a.get('content', '')[:300]}...")
        
        rel = input("Relevant? (1/0): ").strip()
        if rel.lower() == 'exit':
            break
            
        if rel == "1":
            risk_type = input("risk_type (port_congestion/natural_disaster/geopolitical/labor_strike/transport_delay/other): ").strip().lower()
            while risk_type not in ["port_congestion", "natural_disaster", "geopolitical", "labor_strike", "transport_delay", "other"]:
                print("Invalid risk_type. Try again.")
                risk_type = input("risk_type: ").strip().lower()
                
            severity = input("severity (1-5): ").strip()
            while severity not in ["1", "2", "3", "4", "5"]:
                print("Invalid severity. Must be 1-5.")
                severity = input("severity (1-5): ").strip()
        else:
            risk_type, severity = "other", "0"
            
        conf = input("your confidence (0.0-1.0): ").strip()
        try:
            conf_val = float(conf)
            if not (0.0 <= conf_val <= 1.0):
                conf_val = 0.5
        except ValueError:
            conf_val = 0.5

        labeled.append({
            "article_id": a.get("_id"),  # Maintain traceability to MongoDB
            "text": a.get("title", "") + " " + a.get("content", ""),
            "relevant": int(rel),
            "risk_type": risk_type,
            "severity": int(severity),
            "confidence": conf_val
        })

        # Save incrementally — don't lose work if you stop halfway
        with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
            json.dump(labeled, out, indent=2, ensure_ascii=False)

    print(f"\n✅ Done. Saved {len(labeled)} labeled records to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()