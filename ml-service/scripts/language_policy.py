# ml-service/scripts/language_policy.py
"""
Single source of truth for what happens to a non-English article.
To add translation later: add language codes to TRANSLATE_LANGUAGES below.
Nothing else in the pipeline needs to change.
"""

# Languages we'll eventually translate + include, instead of excluding outright.
# Empty today — every non-English id gets excluded. Add e.g. {"es", "uk"} later
# once a translation step actually exists.
TRANSLATE_LANGUAGES = TRANSLATE_LANGUAGES = {"es", "uk", "ru"}


def classify_language_ids(lang_map: dict) -> tuple[set, set]:
    """
    lang_map: {article_id: detected_language_code}
    Returns: (exclude_ids, translate_queue_ids)
    """
    exclude_ids = set()
    translate_ids = set()

    for article_id, lang in lang_map.items():
        if lang in TRANSLATE_LANGUAGES:
            translate_ids.add(article_id)
        else:
            exclude_ids.add(article_id)

    return exclude_ids, translate_ids