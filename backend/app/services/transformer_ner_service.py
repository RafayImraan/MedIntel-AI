import re
from functools import lru_cache

try:
    from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline
except Exception:  # pragma: no cover
    AutoModelForTokenClassification = None
    AutoTokenizer = None
    pipeline = None

# Lightweight clinical NER model; fallback chain handles offline/unavailable model.
MODEL_ID = "d4data/biomedical-ner-all"


@lru_cache
def _get_pipeline():
    if pipeline is None or AutoTokenizer is None or AutoModelForTokenClassification is None:
        return None

    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
        model = AutoModelForTokenClassification.from_pretrained(MODEL_ID)
        return pipeline(
            "token-classification",
            model=model,
            tokenizer=tokenizer,
            aggregation_strategy="simple",
        )
    except Exception:
        return None


def _normalize_entity_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def extract_transformer_entities(text: str) -> dict[str, list[str]]:
    ner = _get_pipeline()
    if ner is None:
        return {"entities": []}

    try:
        preds = ner(text)
    except Exception:
        return {"entities": []}

    entities = []
    for p in preds:
        val = _normalize_entity_text(str(p.get("word", "")))
        if not val:
            continue
        entities.append(val)

    # Deduplicate while preserving order.
    seen = set()
    deduped = []
    for item in entities:
        if item in seen:
            continue
        seen.add(item)
        deduped.append(item)

    return {"entities": deduped}
