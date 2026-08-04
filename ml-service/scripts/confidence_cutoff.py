# ml-service/scripts/confidence_cutoff.py
import json
import sys
from pathlib import Path
from sklearn.metrics import precision_recall_curve

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.inference.predictor import predictor

def analyze_cutoff():
    print("Loading test data...")
    with open(PROJECT_ROOT / "datasets" / "processed" / "test_data.json", "r", encoding="utf-8") as f:
        test_data = json.load(f)

    print(f"Running predictions on {len(test_data)} rows...")
    positive_probs = []
    true_labels = []

    for i, row in enumerate(test_data):
        text = row.get("text", "")
        true_label = int(row.get("relevant", 0))
        true_labels.append(true_label)

        result = predictor.predict(text)
        # FIX: relevant_confidence is confidence of the PREDICTED class, not
        # necessarily P(relevant=1). Convert to true positive-class probability.
        if result["relevant"] == 1:
            p_positive = result["relevant_confidence"]
        else:
            p_positive = 1 - result["relevant_confidence"]
        positive_probs.append(p_positive)

        if (i + 1) % 50 == 0:
            print(f"  Processed {i+1}/{len(test_data)}")

    print("\nCalculating precision-recall curve...")
    precision, recall, thresholds = precision_recall_curve(true_labels, positive_probs)

    target_precision = 0.80
    idx = next((i for i, p in enumerate(precision) if p >= target_precision), None)

    if idx is not None and idx < len(thresholds):
        print(f"\nSUGGESTED CUTOFF FOR BACKEND ALERTS:")
        print(f"Threshold: {thresholds[idx]:.3f}")
        print(f"Precision: {precision[idx]:.2f}")
        print(f"Recall:    {recall[idx]:.2f}")
        print(f"\nAction: Backend triggers Alert only if P(relevant) >= {thresholds[idx]:.3f}")
    else:
        print("\nNo threshold hits 80% precision. Default 0.65 for MVP.")
        print("Action: Backend triggers Alert only if P(relevant) >= 0.650")

if __name__ == "__main__":
    analyze_cutoff()