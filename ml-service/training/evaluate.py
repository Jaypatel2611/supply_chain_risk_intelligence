"""
Evaluates the trained checkpoint against test_data.json.
Prints classification report + confusion matrix, and returns a
JSON-serializable metrics dict for programmatic use.

Run from ml-service/ with venv active:
    python -m training.evaluate
"""
import json
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from transformers import DistilBertTokenizerFast
from sklearn.metrics import classification_report, confusion_matrix

from training.dataset import SCRIPDataset, RISK_TYPE_LABELS
from training.model import SCRIPClassifier

DATA_DIR = Path(__file__).resolve().parents[2] / "datasets" / "processed"
MODEL_DIR = Path(__file__).resolve().parents[1] / "models" / "checkpoints"


def run_evaluation():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert/distilbert-base-uncased")

    with open(DATA_DIR / "test_data.json", "r", encoding="utf-8") as f:
        test_data = json.load(f)

    test_ds = SCRIPDataset(test_data, tokenizer)
    test_loader = DataLoader(test_ds, batch_size=16)

    model = SCRIPClassifier(num_risk_types=len(RISK_TYPE_LABELS)).to(device)
    model.load_state_dict(torch.load(MODEL_DIR / "best_model.pt", map_location=device))
    model.eval()

    all_rel_preds, all_rel_true = [], []
    all_risk_preds, all_risk_true = [], []

    with torch.no_grad():
        for batch in test_loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)

            rel_logits, risk_logits = model(input_ids, attention_mask)
            all_rel_preds.extend(rel_logits.argmax(dim=1).cpu().tolist())
            all_rel_true.extend(batch["relevant_label"].tolist())
            all_risk_preds.extend(risk_logits.argmax(dim=1).cpu().tolist())
            all_risk_true.extend(batch["risk_type_label"].tolist())

    rel_report = classification_report(
        all_rel_true, all_rel_preds, target_names=["not_relevant", "relevant"], output_dict=True
    )
    risk_report = classification_report(
        all_risk_true, all_risk_preds, target_names=RISK_TYPE_LABELS, output_dict=True
    )
    cm = confusion_matrix(all_risk_true, all_risk_preds).tolist()

    metrics = {
        "relevance": rel_report,
        "risk_type": risk_report,
        "confusion_matrix": cm,
        "confusion_matrix_labels": RISK_TYPE_LABELS,
    }

    # persist for GET /metrics/{model_id}
    with open(MODEL_DIR / "best_model_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    run_evaluation()