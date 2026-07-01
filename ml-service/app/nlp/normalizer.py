from typing import Any


def normalize_text(text: str) -> dict[str, Any]:
    """
    Tokenize and lemmatize text using spaCy.

    spaCy is imported lazily so that modules depending on this file can be
    imported in test environments where spaCy is not installed.  The import
    failure is surfaced only when normalize_text() is actually called without
    the package present.
    """
    try:
        import spacy  # noqa: PLC0415
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "spaCy is required for normalize_text(). "
            "Install it with: pip install spacy && python -m spacy download en_core_web_sm"
        ) from exc

    # Load the model once and cache it on this module for reuse.
    if not hasattr(normalize_text, "_nlp"):
        normalize_text._nlp = spacy.load("en_core_web_sm")  # type: ignore[attr-defined]

    nlp = normalize_text._nlp  # type: ignore[attr-defined]
    doc = nlp(text or "")

    tokens = []
    lemmas = []

    for token in doc:
        if token.is_space:
            continue

        tokens.append({
            "text": token.text,
            "lemma": token.lemma_.lower(),
            "pos": token.pos_,
            "is_alpha": token.is_alpha,
            "is_punct": token.is_punct,
        })

        if token.is_alpha:
            lemmas.append(token.lemma_.lower())

    return {
        "originalText": text or "",
        "lemmatizedText": " ".join(lemmas),
        "tokens": tokens,
        "method": "spacy_lemmatization_v1",
    }
