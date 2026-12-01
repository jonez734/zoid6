"""``zoid6 --install`` is answered by zoid6's own install, not forwarded to bed, and it runs bank install after the
bed check. Bed's --install is still bed's."""

import importlib
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, "/home/opencode/data/work/zoid6/src")
zmain = importlib.import_module("zoid6.main")


def test_zoid6_install_is_intercepted_before_bed():
    with patch.object(zmain, "_run_zoid6_install", return_value=0) as ran, \
         patch.object(sys, "argv", ["zoid6", "--install"]), \
         patch("bed.main.main") as bed_main:
        with pytest.raises(SystemExit) as exc:
            zmain.main()
    assert exc.value.code == 0
    ran.assert_called_once()
    bed_main.assert_not_called()


def test_other_arguments_still_go_to_bed():
    with patch.object(sys, "argv", ["zoid6", "--databasename", "zoid6test"]), \
         patch("bed.main.main") as bed_main:
        zmain.main()
    bed_main.assert_called_once()
    assert "--install" not in sys.argv


def test_the_install_result_becomes_the_exit_code():
    with patch.object(zmain, "_run_zoid6_install", return_value=1), \
         patch.object(sys, "argv", ["zoid6", "--install"]), \
         patch("bed.main.main"):
        with pytest.raises(SystemExit) as exc:
            zmain.main()
    assert exc.value.code == 1
