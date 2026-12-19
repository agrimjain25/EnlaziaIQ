from backend import engine, i18n


def test_every_fact_has_a_translation_in_every_language():
    for lang in ("hi", "nl", "es"):
        table = {"hi": i18n.HI, "nl": i18n.NL, "es": i18n.ES}[lang]
        missing = [k for k in engine.FACTS if k not in table]
        assert not missing, f"{lang} is missing translations for: {missing}"


def test_translated_catalog_differs_from_english():
    for lang in ("hi", "nl", "es"):
        cat = i18n.catalog_questions(engine.FACTS, lang)
        same = [k for k, v in cat.items() if v["label"] == engine.FACTS[k]["label"] and len(engine.FACTS[k]["label"]) > 12]
        assert not same, f"{lang} still shows English labels for: {same}"
