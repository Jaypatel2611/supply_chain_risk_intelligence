import torch.nn as nn
from transformers import DistilBertModel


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
        pooled = self.dropout(outputs.last_hidden_state[:, 0])  # [CLS] token
        return self.relevant_head(pooled), self.risk_type_head(pooled)