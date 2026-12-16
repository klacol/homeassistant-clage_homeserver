"""Tests for the integration translations."""

import json
from pathlib import Path

TRANSLATION_DIR = (
    Path(__file__).parent.parent
    / "custom_components"
    / "clage_homeserver"
    / "translations"
)


def _key_paths(value, prefix=()):
    if not isinstance(value, dict):
        return set()
    paths = set()
    for key, item in value.items():
        path = (*prefix, key)
        paths.add(path)
        paths.update(_key_paths(item, path))
    return paths


def test_translations_have_same_keys():
    """Test that German and English translations contain the same keys."""
    de = json.loads((TRANSLATION_DIR / "de.json").read_text(encoding="utf-8"))
    en = json.loads((TRANSLATION_DIR / "en.json").read_text(encoding="utf-8"))
    assert _key_paths(de) == _key_paths(en)


def test_translations_are_complete():
    """Test that service translations exist and no docs_url placeholder remains."""
    services = {
        "set_temperature",
        "set_flow_limit",
        "set_temperature_limit",
        "set_load_shedding",
        "set_sound",
    }
    for language in ("de", "en"):
        path = TRANSLATION_DIR / f"{language}.json"
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)

        assert "{docs_url}" not in text
        assert services <= set(data["services"])
