"""zoid6 config names the sign-in callable, and it resolves against bbsengine6's contract stub.

auth.authenticate is "module:attr". For now zoid6 uses bed's authenticate; it can name its own function later.
"""

import json
from pathlib import Path

import zoid6
from bbsengine6 import module as be6_module

ROOT = Path(zoid6.__file__).resolve().parents[2]
SRC = ROOT / "src" / "zoid6" / "data" / "zoid6.json"


def _spec():
    return json.loads(SRC.read_text())["auth"].get("authenticate")


def test_zoid6_config_names_an_authenticate_callable():
    assert _spec() == "bed.tools.authenticate:authenticate"


def test_the_configured_callable_matches_the_contract():
    fn = be6_module.resolve_callable(_spec(), be6_module._stub_authenticate)
    assert callable(fn)
