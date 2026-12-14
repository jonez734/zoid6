"""zoid6 --install: create zoid6_bank and issue the install pool, once.

It refuses a non-superuser, and it refuses when bed's engine schema is missing (bed --install must run first). When both
pass it issues the pool through BankService.issue, then reports zoid6's share. A rerun issues nothing more.
"""

import importlib
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, "/home/opencode/data/work/zoid6/src")

install = importlib.import_module("zoid6.install_bank")


def _args():
    return MagicMock(debug=False, databasename="zoid6test")


def test_a_non_superuser_is_refused_before_any_write():
    bank = MagicMock()
    with patch.object(install, "checksuperuser") as su, \
         patch.object(install, "bank_service", return_value=bank):
        su.main.return_value = False
        result = install.run_install(_args(), conn=MagicMock())
    assert result["success"] is False
    bank.issue.assert_not_called()
    bank.install_app_account.assert_not_called()


def test_bed_not_installed_is_refused_before_any_write():
    bank = MagicMock()
    with patch.object(install, "checksuperuser") as su, \
         patch.object(install, "bed_installed", return_value=False), \
         patch.object(install, "bank_service", return_value=bank):
        su.main.return_value = True
        result = install.run_install(_args(), conn=MagicMock())
    assert result["success"] is False
    assert "bed --install" in result["message"]
    bank.issue.assert_not_called()


def test_a_superuser_with_bed_installed_issues_the_pool_once():
    bank = MagicMock()
    bank.get_balance.return_value = 0
    bank.issue.return_value = {"success": True}
    with patch.object(install, "checksuperuser") as su, \
         patch.object(install, "bed_installed", return_value=True), \
         patch.object(install, "pool_already_issued", return_value=False), \
         patch.object(install, "pool_allocation", return_value={"pool": 10_000_000, "apps": {"empyre": 100_000, "casino": 100_000}}), \
         patch.object(install, "bank_service", return_value=bank):
        su.main.return_value = True
        result = install.run_install(_args(), conn=MagicMock())
    assert result["success"] is True
    bank.issue.assert_called_once()
    app, amount, reason = bank.issue.call_args.args[:3]
    assert app == "zoid6"
    assert amount == 10_000_000
    assert bank.issue.call_args.kwargs["sysop"] is True


def test_the_pool_issue_is_refused_when_the_bank_refuses():
    bank = MagicMock()
    bank.get_balance.return_value = 0
    bank.issue.return_value = {"success": False, "message": "no sysop"}
    with patch.object(install, "checksuperuser") as su, \
         patch.object(install, "bed_installed", return_value=True), \
         patch.object(install, "pool_already_issued", return_value=False), \
         patch.object(install, "pool_allocation", return_value={"pool": 10_000_000, "apps": {}}), \
         patch.object(install, "bank_service", return_value=bank):
        su.main.return_value = True
        result = install.run_install(_args(), conn=MagicMock())
    assert result["success"] is False


def test_zoid6s_share_is_the_pool_minus_the_apps():
    alloc = install.share_for_zoid6({"pool": 10_000_000, "apps": {"empyre": 100_000, "casino": 100_000}})
    assert alloc == 9_800_000


def test_the_allocation_is_read_from_zoid6_json():
    alloc = install.pool_allocation()
    assert alloc["pool"] == 10_000_000
    assert alloc["apps"]["empyre"] == 100_000
    assert alloc["apps"]["casino"] == 100_000


def test_the_install_creates_zoid6_bank_before_it_issues_the_pool():
    """issue() only credits existing accounts, so the install must create zoid6_bank first (get_or_create, zero balance)."""
    bank = MagicMock()
    bank.get_balance.return_value = 0
    bank.issue.return_value = {"success": True}
    order = []
    bank.account.get_or_create.side_effect = lambda *a, **k: order.append("create") or {"moniker": "zoid6_bank"}
    bank.issue.side_effect = lambda *a, **k: order.append("issue") or {"success": True}
    with patch.object(install, "checksuperuser") as su, \
         patch.object(install, "bed_installed", return_value=True), \
         patch.object(install, "pool_already_issued", return_value=False), \
         patch.object(install, "pool_allocation", return_value={"pool": 10_000_000, "apps": {"empyre": 100_000, "casino": 100_000}}), \
         patch.object(install, "bank_service", return_value=bank):
        su.main.return_value = True
        install.run_install(_args(), conn=MagicMock())
    bank.account.get_or_create.assert_called_once_with("zoid6_bank", 0)
    assert order == ["create", "issue"]


def test_the_bank_service_exposes_get_or_create_through_its_account():
    """Guards the call path: get_or_create is on BankService.account, not on BankService. A blanket MagicMock hid this."""
    import bbsengine6.bank.bank as bank_mod

    assert not hasattr(bank_mod.BankService, "get_or_create")
    assert hasattr(bank_mod.Account, "get_or_create")
