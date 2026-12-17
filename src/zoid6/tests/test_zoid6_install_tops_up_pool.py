"""zoid6d --install issues the pool once. The install's own issue row is the marker, not the balance.

The pool is drawn down by the apps and the sawmill, so a low balance is not a shortfall. Issuing a shortfall re-creates money:
the pool is issued again on every run. A rerun after the pool was issued issues nothing.
"""

from unittest.mock import MagicMock, patch

import pytest

from zoid6 import install_bank


def _args():
    return MagicMock(debug=False, databasename="zoid6test")


def _run(issued_before: bool, held: int = 0):
    svc = MagicMock()
    svc.get_balance.return_value = held
    svc.issue.return_value = {"success": True}
    with patch.object(install_bank, "bank_service", return_value=svc), \
         patch.object(install_bank, "checksuperuser") as su, \
         patch.object(install_bank, "bed_installed", return_value=True), \
         patch.object(install_bank, "pool_already_issued", return_value=issued_before), \
         patch.object(install_bank, "pool_allocation", return_value={"pool": 10_000_000, "apps": {}}):
        su.main.return_value = True
        result = install_bank.run_install(_args(), conn=MagicMock(), pool=MagicMock())
    return result, svc


@pytest.mark.unit
def test_an_already_issued_pool_issues_nothing_even_when_drawn_down():
    result, svc = _run(issued_before=True, held=1)
    assert result["skipped"] is True
    svc.issue.assert_not_called()


@pytest.mark.unit
def test_a_pool_never_issued_is_issued_in_full():
    result, svc = _run(issued_before=False, held=0)
    assert result["success"] is True
    assert svc.issue.call_args.args[1] == 10_000_000


@pytest.mark.unit
def test_a_drawn_down_issued_pool_is_not_reissued():
    """The case that matters: the pool was issued, then the apps drew it below the allocation. A balance rule would
    re-issue the shortfall here; the marker must not."""
    result, svc = _run(issued_before=True, held=9_000_000)
    assert result["skipped"] is True
    svc.issue.assert_not_called()


@pytest.mark.unit
def test_an_issued_pool_drawn_to_zero_is_not_reissued():
    """The balance rule re-issues a pool at zero. The marker must not: the pool was issued, and the apps spent it."""
    result, svc = _run(issued_before=True, held=0)
    assert result["skipped"] is True
    svc.issue.assert_not_called()


@pytest.mark.unit
def test_the_pool_marker_reads_the_named_column_from_a_dict_row():
    """database.cursor returns dict rows by default; the marker must read 'exists', not row[0]."""
    conn = MagicMock()
    cur = MagicMock()
    cur.fetchone.return_value = {"exists": True}
    conn.cursor.return_value.__enter__.return_value = cur
    assert install_bank.pool_already_issued(conn=conn) is True
