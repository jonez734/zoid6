"""zoid6 --install issues the pool up to its allocation, once. A pool that holds less than the allocation is topped up by
the shortfall. The old rule skipped any pool above zero, so a pool drained to 1 could never be restored.
"""

from unittest.mock import MagicMock, patch

import pytest

from zoid6 import install_bank


def _args():
    return MagicMock(debug=False, databasename="zoid6test")


@pytest.mark.unit
def test_a_pool_at_its_allocation_issues_nothing():
    svc = MagicMock()
    svc.get_balance.return_value = 10_000_000
    with patch.object(install_bank, "bank_service", return_value=svc), \
         patch.object(install_bank, "checksuperuser") as su, \
         patch.object(install_bank, "bed_installed", return_value=True), \
         patch.object(install_bank, "pool_allocation", return_value={"pool": 10_000_000, "apps": {}}):
        su.main.return_value = True
        install_bank.run_install(_args(), conn=MagicMock(), pool=MagicMock())
    svc.issue.assert_not_called()


@pytest.mark.unit
def test_a_drained_pool_is_topped_up_by_the_shortfall():
    svc = MagicMock()
    svc.get_balance.return_value = 1
    svc.issue.return_value = {"success": True}
    with patch.object(install_bank, "bank_service", return_value=svc), \
         patch.object(install_bank, "checksuperuser") as su, \
         patch.object(install_bank, "bed_installed", return_value=True), \
         patch.object(install_bank, "pool_allocation", return_value={"pool": 10_000_000, "apps": {}}):
        su.main.return_value = True
        result = install_bank.run_install(_args(), conn=MagicMock(), pool=MagicMock())
    assert result["success"] is True
    assert svc.issue.call_args.args[1] == 10_000_000 - 1


@pytest.mark.unit
def test_a_missing_pool_is_issued_in_full():
    svc = MagicMock()
    svc.get_balance.return_value = 0
    svc.issue.return_value = {"success": True}
    with patch.object(install_bank, "bank_service", return_value=svc), \
         patch.object(install_bank, "checksuperuser") as su, \
         patch.object(install_bank, "bed_installed", return_value=True), \
         patch.object(install_bank, "pool_allocation", return_value={"pool": 10_000_000, "apps": {}}):
        su.main.return_value = True
        install_bank.run_install(_args(), conn=MagicMock(), pool=MagicMock())
    assert svc.issue.call_args.args[1] == 10_000_000
