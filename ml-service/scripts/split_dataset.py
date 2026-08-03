# ml-service/scripts/split_dataset.py
import json
from pathlib import Path
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = PROJECT_ROOT / "datasets" / "processed"

def stratify_key(row):
    if row.get("relevant") == 0:
        return "0_negative"
    return f"1_{row.get('risk_type', 'other')}"

def main():
    with open(PROCESSED / "final_dataset.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    stray_count = 0
    for row in data:
        if row.get("relevant") == 1 and row.get("risk_type") == "other":
            row["relevant"] = 0
            stray_count += 1
    if stray_count:
        print(f"⚠ Folded {stray_count} 'relevant=1, risk_type=other' rows into negative class.")

    labels = [stratify_key(r) for r in data]

    train_data, temp_data = train_test_split(
        data, test_size=0.3, stratify=labels, random_state=42
    )
    temp_labels = [stratify_key(r) for r in temp_data]
    val_data, test_data = train_test_split(
        temp_data, test_size=0.5, stratify=temp_labels, random_state=42
    )

    print(f"Train: {len(train_data)} | Val: {len(val_data)} | Test: {len(test_data)}")

    for name, split in [("train_data.json", train_data), ("val_data.json", val_data), ("test_data.json", test_data)]:
        with open(PROCESSED / name, "w", encoding="utf-8") as f:
            json.dump(split, f, indent=2, ensure_ascii=False)
    print("✅ Saved train/val/test splits")

if __name__ == "__main__":
    main()