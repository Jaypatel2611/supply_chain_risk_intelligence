# ml-service/scripts/build_final_dataset.py
import json
import random
from pathlib import Path
from collections import Counter

random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = PROJECT_ROOT / "datasets" / "processed"

RISK_TYPES = ["other", "geopolitical", "labor_strike", "port_congestion", "natural_disaster", "transport_delay"]
NEGATIVE_CAP = 1000

def load(name):
    path = PROCESSED / name
    if not path.exists():
        print(f"⚠ {name} not found, skipping.")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    manual = load("labeling_batch1.json")          # tag: manual
    llm_verified = load("training_data_pseudo4.json") # tag: llm_verified (the 1,728-row pass)
    translated = load("translated_labeled.json")   # tag: translated_llm

    for row in manual:
        row["source"] = "manual"
    for row in llm_verified:
        row["source"] = "llm_verified"
    # translated rows already tagged "translated_llm"

    # Merge in trust-priority order — manual wins ties, then llm_verified, then translated
    seen = {}
    for tier in [manual, llm_verified, translated]:
        for row in tier:
            aid = row.get("article_id")
            if aid and aid not in seen:
                seen[aid] = row

    all_rows = list(seen.values())
    print(f"Total merged (pre-balance): {len(all_rows)}")

    positives = [r for r in all_rows if r.get("relevant") == 1]
    negatives = [r for r in all_rows if r.get("relevant") == 0]

    negatives_sampled = random.sample(negatives, min(NEGATIVE_CAP, len(negatives)))
    final_dataset = positives + negatives_sampled

    print(f"Final: {len(positives)} positive, {len(negatives_sampled)} negative, {len(final_dataset)} total")
    print("\nCategory distribution:")
    print(Counter(r.get("risk_type", "other") for r in final_dataset))

    with open(PROCESSED / "final_dataset.json", "w", encoding="utf-8") as f:
        json.dump(final_dataset, f, indent=2, ensure_ascii=False)
    print(f"\n✅ Saved to final_dataset.json")

if __name__ == "__main__":
    main()