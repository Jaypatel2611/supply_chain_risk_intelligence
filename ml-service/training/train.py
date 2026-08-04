"""
SCRIP DistilBERT fine-tuning script.
Originally run on Google Colab (T4 GPU). Reproduced here as the
canonical offline training pipeline referenced in the model registry.

Run from ml-service/ with venv active:
    python -m training.train
"""
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.utils.data import DataLoader
from transformers import DistilBertTokenizerFast
from sklearn.utils.class_weight import compute_class_weight

from training.dataset import SCRIPDataset, RISK_TYPE_LABELS, LABEL2ID

DATA_DIR = Path(__file__).resolve().parents[2] / "datasets" / "processed"
MODEL_DIR = Path(__file__).resolve().parents[1] / "models" / "checkpoints"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def load_split(name):
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert/distilbert-base-uncased")
    train_data = load_split("train_data.json")
    val_data = load_split("val_data.json")

    train_ds = SCRIPDataset(train_data, tokenizer)
    val_ds = SCRIPDataset(val_data, tokenizer)
    train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=16)

    risk_labels_train = [LABEL2ID.get(r["risk_type"], 0) if r["relevant"] == 1 else 0 for r in train_data]
    risk_weights = compute_class_weight("balanced", classes=np.arange(len(RISK_TYPE_LABELS)), y=risk_labels_train)
    risk_weights = torch.tensor(risk_weights, dtype=torch.float).to(device)

    relevant_labels_train = [r["relevant"] for r in train_data]
    relevant_weights = compute_class_weight("balanced", classes=np.array([0, 1]), y=relevant_labels_train)
    relevant_weights = torch.tensor(relevant_weights, dtype=torch.float).to(device)

    print(f"Risk weights: {dict(zip(RISK_TYPE_LABELS, risk_weights.tolist()))}")

    from training.model import SCRIPClassifier
    model = SCRIPClassifier(num_risk_types=len(RISK_TYPE_LABELS)).to(device)
    optimizer = AdamW(model.parameters(), lr=2e-5)
    relevant_loss_fn = nn.CrossEntropyLoss(weight=relevant_weights)
    risk_loss_fn = nn.CrossEntropyLoss(weight=risk_weights)

    best_val_loss = float("inf")
    patience, patience_counter = 3, 0
    max_epochs = 15

    for epoch in range(max_epochs):
        model.train()
        train_loss = 0
        for batch in train_loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            relevant_label = batch["relevant_label"].to(device)
            risk_label = batch["risk_type_label"].to(device)

            optimizer.zero_grad()
            rel_logits, risk_logits = model(input_ids, attention_mask)
            loss = relevant_loss_fn(rel_logits, relevant_label) + risk_loss_fn(risk_logits, risk_label)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()

        avg_train_loss = train_loss / len(train_loader)

        model.eval()
        val_loss = 0
        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                relevant_label = batch["relevant_label"].to(device)
                risk_label = batch["risk_type_label"].to(device)

                rel_logits, risk_logits = model(input_ids, attention_mask)
                loss = relevant_loss_fn(rel_logits, relevant_label) + risk_loss_fn(risk_logits, risk_label)
                val_loss += loss.item()

        avg_val_loss = val_loss / len(val_loader)
        print(f"Epoch {epoch+1}/{max_epochs} | train_loss={avg_train_loss:.4f} | val_loss={avg_val_loss:.4f}")

        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            patience_counter = 0
            torch.save(model.state_dict(), MODEL_DIR / "best_model.pt")
            print("  New best model saved.")
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"  Early stopping at epoch {epoch+1}")
                break

    with open(MODEL_DIR / "label_map.json", "w") as f:
        json.dump(LABEL2ID, f, indent=2)

    print(f"\nTraining complete. Best val_loss: {best_val_loss:.4f}")


if __name__ == "__main__":
    main()