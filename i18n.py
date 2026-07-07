import json
import os
import config

_translations = {}

def load_language(lang):
    global _translations
    filepath = os.path.join("locales", f"{lang}.json")
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            _translations = json.load(f)
    else:
        _translations = {}

def t(key):
    return _translations.get(key, key)

load_language(config.settings.get("language", "ru"))
