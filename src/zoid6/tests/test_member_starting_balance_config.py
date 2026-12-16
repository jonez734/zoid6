"""The member starting bank amount is configuration, not a literal in the migration code.

zoid6.json's root bank.starting_balance is loaded by bed.main._apply_bank_config, which configures bbsengine6.bank. The
value applies to new-member funding and the legacy zero-credit migration.
"""

import json
from pathlib import Path

import pytest

from bbsengine6 import bank
from bed.main import _apply_bank_config

CONFIG = Path(__file__).resolve().parents[1] / "data" / "zoid6.json"


@pytest.mark.unit
def test_zoid6_config_sets_the_new_member_starting_amount_to_1000():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    assert cfg["bank"]["starting_balance"] == 1000


@pytest.mark.unit
def test_zoid6_bank_config_is_applied_to_bbsengine6():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    original = bank.get_starting_balance()
    try:
        _apply_bank_config(cfg)
        assert bank.get_starting_balance() == 1000
    finally:
        bank.configure(starting_balance=original)


@pytest.mark.unit
def test_the_credits_amount_is_not_hardcoded_in_zoid6_member_migration_code():
    """The consumer must read bank.get_starting_balance() from the configured bank module, not literal 1000."""
    from zoid6 import main
    src = Path(main.__file__).read_text(encoding="utf-8")
    assert "1000" not in src
