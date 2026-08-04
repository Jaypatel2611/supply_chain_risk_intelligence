import torch
from torch.utils.data import Dataset

RISK_TYPE_LABELS = ["other", "geopolitical", "labor_strike", "port_congestion", "natural_disaster", "transport_delay"]
LABEL2ID = {label: i for i, label in enumerate(RISK_TYPE_LABELS)}
ID2LABEL = {i: label for label, i in LABEL2ID.items()}


class SCRIPDataset(Dataset):
    def __init__(self, rows, tokenizer, max_length=256):
        self.rows = rows
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, idx):
        row = self.rows[idx]
        text = row.get("text", "")[:2000]

        encoding = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt"
        )

        relevant = int(row.get("relevant", 0))
        risk_type = row.get("risk_type", "other") if relevant == 1 else "other"
        risk_label = LABEL2ID.get(risk_type, 0)

        return {
            "input_ids": encoding["input_ids"].squeeze(),
            "attention_mask": encoding["attention_mask"].squeeze(),
            "relevant_label": torch.tensor(relevant, dtype=torch.long),
            "risk_type_label": torch.tensor(risk_label, dtype=torch.long)
        }