# ml-service/app/inference/predictor.py
import json
import torch
import re
import torch.nn as nn
from pathlib import Path
from transformers import DistilBertModel, DistilBertTokenizerFast

MODEL_DIR = Path(__file__).resolve().parents[2] / "models" / "checkpoints"

# Define the model architecture again so PyTorch knows how to load the weights
class SCRIPClassifier(nn.Module):
    def __init__(self, num_risk_types=6):
        super().__init__()
        self.bert = DistilBertModel.from_pretrained("distilbert/distilbert-base-uncased")
        hidden_size = self.bert.config.hidden_size
        self.dropout = nn.Dropout(0.1)
        self.relevant_head = nn.Linear(hidden_size, 2)
        self.risk_type_head = nn.Linear(hidden_size, num_risk_types)

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled = self.dropout(outputs.last_hidden_state[:, 0])
        return self.relevant_head(pooled), self.risk_type_head(pooled)

class SCRIPPredictor:
    """Loads model once at import/startup. Everything downstream calls .predict()."""
    def __init__(self):
        with open(MODEL_DIR / "label_map.json") as f:
            self.label2id = json.load(f)
        self.id2label = {v: k for k, v in self.label2id.items()}

        self.device = torch.device("cpu") # Quantized models run on CPU
        self.tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert/distilbert-base-uncased")

        # 1. Initialize the standard model
        self.model = SCRIPClassifier(num_risk_types=len(self.label2id)).to(self.device)
        
        # 2. Apply quantization structure BEFORE loading weights
        self.model = torch.quantization.quantize_dynamic(
            self.model, {torch.nn.Linear}, dtype=torch.qint8
        )
        
        # 3. Load the quantized weights
        self.model.load_state_dict(torch.load(MODEL_DIR / "best_model_quantized.pt", map_location=self.device))
        self.model.eval()
        print(f"✅ SCRIP quantized model loaded on {self.device}")

    def predict(self, text: str) -> dict:
        encoding = self.tokenizer(
            text[:2000], truncation=True, padding="max_length",
            max_length=256, return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            rel_logits, risk_logits = self.model(encoding["input_ids"], encoding["attention_mask"])

        rel_probs = torch.softmax(rel_logits, dim=1)[0]
        risk_probs = torch.softmax(risk_logits, dim=1)[0]

        relevant = int(rel_probs.argmax().item())
        relevant_confidence = float(rel_probs.max().item())

        risk_type_id = int(risk_probs.argmax().item())
        risk_type = self.id2label.get(risk_type_id, "other")
        risk_confidence = float(risk_probs.max().item())

        # ==========================================
        # CAVEMAN FIX: Rule-based guard for natural_disaster false positives
        # ==========================================
        NATURAL_DISASTER_KEYWORDS = re.compile(r"\b(earthquake|flood|hurricane|wildfire|storm|typhoon)\b")

        if risk_type == "natural_disaster" and not NATURAL_DISASTER_KEYWORDS.search(text.lower()):
            # ML says natural_disaster but no supporting keyword — likely a false positive
            risk_type = "other"
            risk_confidence = risk_confidence * 0.5  # flag as low-confidence override
        # ==========================================

        return {
            "relevant": relevant,
            "relevant_confidence": round(relevant_confidence, 4),
            "risk_type": risk_type if relevant == 1 else "other",
            "risk_type_confidence": round(risk_confidence, 4),
            "method": "distilbert"
        }

# Module-level singleton
predictor = SCRIPPredictor()