"""``zoid6d --install`` issues the database pool after bed's install."""

import importlib
import json
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, "/home/opencode/data/work/zoid6/src")
zmain = importlib.import_module("zoid6.main")


def test_zoid6d_install_is_intercepted_before_bed():
    with patch.object(zmain, "_run_zoid6_install", return_value=0) as ran:
        with patch.object(sys, "argv", ["zoid6d", "--install"]):
            with patch("bed.main.main") as bed_main:
                with pytest.raises(SystemExit) as exc:
                    zmain.main()
    assert exc.value.code == 0
    ran.assert_called_once()
    bed_main.assert_not_called()


def test_other_arguments_still_go_to_bed():
    with patch.object(sys, "argv", ["zoid6d", "--databasename", "zoid6test"]):
        with patch("bed.main.main") as bed_main:
            zmain.main()
    bed_main.assert_called_once()
    assert "--install" not in sys.argv


def test_the_install_result_becomes_the_exit_code():
    with patch.object(zmain, "_run_zoid6_install", return_value=1):
        with patch.object(sys, "argv", ["zoid6d", "--install"]):
            with patch("bed.main.main"):
                with pytest.raises(SystemExit) as exc:
                    zmain.main()
    assert exc.value.code == 1


def test_install_uses_the_databasename_it_was_given():
    """zoid6d --install --databasename=X must install into X, not read the configured default."""
    args_seen = {}

    def capture(args, **kwargs):
        args_seen["databasename"] = args.databasename
        return None

    with patch.object(sys, "argv", ["zoid6d", "--install", "--databasename=zoid6test"]):
        with patch("bbsengine6.database.getpool", side_effect=lambda a, dbname=None: capture(a) or MagicMock()):
            with patch("bbsengine6.database.connect", return_value=MagicMock(__enter__=lambda s: MagicMock(), __exit__=lambda *a: False)):
                with patch("zoid6.install_bank.run_install", return_value={"success": True}):
                    zmain._run_zoid6_install()
    assert args_seen["databasename"] == "zoid6test"


def test_install_falls_back_to_the_environment_then_zoid6(monkeypatch):
    seen = []
    with patch.object(sys, "argv", ["zoid6d", "--install"]):
        with patch("bbsengine6.database.getpool", side_effect=lambda a, dbname=None: seen.append(a.databasename) or MagicMock()):
            with patch("bbsengine6.database.connect", return_value=MagicMock(__enter__=lambda s: MagicMock(), __exit__=lambda *a: False)):
                with patch("zoid6.install_bank.run_install", return_value={"success": True}):
                    monkeypatch.setenv("ZOID6_DATABASE", "fromenv")
                    zmain._run_zoid6_install()
                    monkeypatch.delenv("ZOID6_DATABASE")
                    zmain._run_zoid6_install()
    assert seen == ["fromenv", "zoid6"]


def test_install_database_defaults_to_selected_config_after_environment(monkeypatch, tmp_path):
    config_path = tmp_path / "zoid6.json"
    config_path.write_text(json.dumps({"database": {"name": "configured_db"}}), encoding="utf-8")
    monkeypatch.setenv("ZOID6_CONFIG", str(config_path))
    monkeypatch.delenv("ZOID6_DATABASE", raising=False)

    assert zmain._install_databasename(["--install"]) == "configured_db"


def test_install_databasename_cli_override_wins_over_environment_and_config(monkeypatch, tmp_path):
    config_path = tmp_path / "zoid6.json"
    config_path.write_text(json.dumps({"database": {"name": "configured_db"}}), encoding="utf-8")
    monkeypatch.setenv("ZOID6_CONFIG", str(config_path))
    monkeypatch.setenv("ZOID6_DATABASE", "environment_db")

    assert zmain._install_databasename(["--install", "--databasename=override_db"]) == "override_db"


def test_install_database_rejects_empty_configured_name(monkeypatch, tmp_path):
    config_path = tmp_path / "zoid6.json"
    config_path.write_text(json.dumps({"database": {"name": "  "}}), encoding="utf-8")
    monkeypatch.setenv("ZOID6_CONFIG", str(config_path))
    monkeypatch.delenv("ZOID6_DATABASE", raising=False)

    assert zmain._install_databasename(["--install"]) == "zoid6"


def test_main_forwards_explicit_database_override_to_bed(monkeypatch):
    args = ["zoid6d", "--databasename", "override_db"]
    with patch.object(zmain, "_resolve_config_path", return_value="/config/zoid6.json"), \
         patch.object(sys, "argv", args), \
         patch("bed.main.main") as bed_main:
        zmain.main()
        forwarded_argv = list(sys.argv)

    bed_main.assert_called_once_with()
    assert forwarded_argv[-2:] == ["--databasename", "override_db"]
