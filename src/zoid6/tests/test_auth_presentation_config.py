"""zoid6 config names the login presentation, and it resolves against bbsengine6's presentation contract.

auth.presentation is "module:attr". zoid6 uses bed's terminal presentation for now; it can name its own later.
"""

import json
from pathlib import Path

import zoid6
from bbsengine6 import module as be6_module

ROOT = Path(zoid6.__file__).resolve().parents[2]
SRC = ROOT / "src" / "zoid6" / "data" / "zoid6.json"


def _spec():
    return json.loads(SRC.read_text())["auth"].get("presentation")


def test_zoid6_config_names_a_presentation():
    assert _spec() == "bed.tools.presentation:prompt_credentials"


def test_the_configured_presentation_matches_the_contract():
    fn = be6_module.resolve_callable(_spec(), be6_module._stub_prompt_credentials)
    assert callable(fn)
