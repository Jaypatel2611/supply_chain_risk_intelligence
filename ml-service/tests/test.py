import spacy

nlp = spacy.load("en_core_web_sm")
doc = nlp("Shipping routes were disrupted by delays")
print(list([(token.text, token.pos_, token.lemma_)] for token in doc))