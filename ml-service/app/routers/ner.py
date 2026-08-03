from fastapi import APIRouter
from pydantic import BaseModel
import spacy

router = APIRouter()
# Load spaCy model (ensure you ran: python -m spacy download en_core_web_sm)
nlp = spacy.load("en_core_web_sm")

class NERRequest(BaseModel):
    text: str

@router.post("/ner")
async def extract_entities(request: NERRequest):
    doc = nlp(request.text[:100000]) # Limit text size to prevent memory spikes
    entities = [{"text": ent.text, "type": ent.label_} for ent in doc.ents if ent.label_ in ["GPE", "ORG", "LOC"]]
    return {"success": True, "data": entities}