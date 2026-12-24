"""deploy_zoid6.sh installs the newest build of each package on its version line.

The script names no wheel: scripts/resolve_wheels.py picks one per package from the
wheels directory. These tests pin that rule, using a temporary directory of fake
wheel names, and check the script itself names no filename.
"""

import importlib.util
import pathlib
import re
import subprocess
import sys

import pytest

SCRIPTS = pathlib.Path(__file__).resolve().parents[3] / "scripts"
RESOLVE = SCRIPTS / "resolve_wheels.py"
DEPLOY = SCRIPTS / "deploy_zoid6.sh"


def _load_resolver():
    spec = importlib.util.spec_from_file_location("resolve_wheels", RESOLVE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def wheels(tmp_path):
    names = [
        # bed: old lines, then two builds on the current 0.6.0.dev line
        "bed-0.0.3.dev20261028130812-py3-none-any.whl",
        "bed-0.4.0.dev20261028100000-py3-none-any.whl",
        "bed-0.5.1.dev20261028100000-py3-none-any.whl",
        "bed-0.6.0.dev20261028100000-py3-none-any.whl",
        "bed-0.6.0.dev20261028174838-py3-none-any.whl",
        # bbsengine6: one build on the current line, and an older 0.4 build the resolver must skip
        "bbsengine6-0.4.0.dev20261028174838-py3-none-any.whl",
        "bbsengine6-0.5.1.dev20261028174838-py3-none-any.whl",
        # letteredolive: builds on the old 0.0.2 line, a bare-timestamp build, and the current 0.1.0 line
        "letteredolive-0.0.2.dev20261028110148-py3-none-any.whl",
        "letteredolive-202610232249-py3-none-any.whl",
        "letteredolive-0.0.2.dev20261028174838-py3-none-any.whl",
        "letteredolive-0.1.1.dev20261028100000-py3-none-any.whl",
        "letteredolive-0.1.1.dev20261028174838-py3-none-any.whl",
    ]
    for n in names:
        (tmp_path / n).write_bytes(b"")
    return tmp_path


@pytest.mark.unit
def test_newest_build_on_the_version_line_wins(wheels):
    r = _load_resolver()
    assert r.resolve(str(wheels), "bed").endswith("bed-0.6.0.dev20261028174838-py3-none-any.whl")


@pytest.mark.unit
def test_bare_timestamp_builds_are_not_picked(wheels):
    r = _load_resolver()
    got = r.resolve(str(wheels), "letteredolive")
    # The newest build on the 0.1.0 line wins; the 0.0.2 line and the bare timestamp are skipped.
    assert got.endswith("letteredolive-0.1.1.dev20261028174838-py3-none-any.whl"), got


@pytest.mark.unit
def test_missing_package_fails_with_a_clear_error(wheels):
    r = _load_resolver()
    with pytest.raises(KeyError, match="casino"):
        r.resolve(str(wheels), "casino")


@pytest.mark.unit
def test_cli_prints_one_path_per_package(wheels):
    proc = subprocess.run(
        [sys.executable, str(RESOLVE), str(wheels), "bed", "bbsengine6", "letteredolive"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    names = [pathlib.Path(x).name.split("-")[0] for x in proc.stdout.split()]
    assert names == ["bed", "bbsengine6", "letteredolive"]


@pytest.mark.unit
def test_cli_fails_when_a_package_has_no_build_on_its_line(wheels):
    proc = subprocess.run(
        [sys.executable, str(RESOLVE), str(wheels), "letteredolive", "casino"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 1
    assert "casino" in proc.stderr


@pytest.mark.unit
def test_deploy_script_names_no_wheel_filename():
    text = DEPLOY.read_text()
    assert not re.search(r"[a-z0-9_]+-\d+\.\d+\.\d+\.dev\d+", text), "a wheel filename is hard-coded"
    assert not re.search(r"^\w+_WHEEL=", text, re.MULTILINE), "a *_WHEEL pin is hard-coded"
    assert "resolve_wheels.py" in text


@pytest.mark.unit
def test_deploy_script_defaults_to_the_zoid6_account_home():
    text = DEPLOY.read_text()
    assert 'ZOID6_HOME="${ZOID6_HOME:-/home/zoid6}"' in text
    assert "NEEDINFO" not in re.sub(r"#.*", "", text).replace("*NEEDINFO*", ""), (
        "a NEEDINFO placeholder is a default value"
    )


@pytest.mark.unit
def test_deploy_script_rejects_a_needinfo_placeholder_by_name():
    # The guard must name the variable it rejects, so the operator knows what to set.
    text = DEPLOY.read_text()
    assert "*NEEDINFO*)" in text
    assert "is not set (value:" in text


@pytest.mark.unit
def test_service_venv_installs_as_the_account_not_jam():
    # jam cannot write the zoid6-owned venv, and install-wheels refuses any user but zoid6. The
    # service install is the account's make target, never a pip call against ZOID6_HOME/venv.
    text = DEPLOY.read_text()
    assert "install-wheels" in text
    assert "sudo -u zoid6" in text
    assert not re.search(r"^\s*(run\s+)?deploy zoid6\.venv", text, re.MULTILINE), (
        "the script must not run deploy zoid6.venv: it refuses any user but zoid6"
    )
    assert not re.search(r'run "\$SERVICE_PY"', text)
    assert "SERVICE_PY" not in text


@pytest.mark.unit
def test_service_install_requires_the_sync_first():
    # The account cannot read the staged wheels; the sync (root) must run before the install.
    text = DEPLOY.read_text()
    assert "sync-zoid6-wheels.sh" in text
    assert "SYNCED" in text


@pytest.mark.unit
def test_zoid6_unit_runs_zoid6d_not_bed():
    """The daemon starts through zoid6's entry point (zoid6d), which resolves the zoid6 config and router.
    Running bed directly starts the generic daemon instead."""
    unit = (pathlib.Path(__file__).resolve().parents[1] / "daemon" / "zoid6.service").read_text(encoding="utf-8")
    exec_line = next(ln for ln in unit.splitlines() if ln.startswith("ExecStart="))
    assert "/bin/zoid6d" in exec_line
    assert "/bin/bed" not in exec_line
    assert "--databasename" not in unit
    assert "--databaseuser" not in unit


def test_pyproject_registers_admin_and_daemon_console_scripts():
    project = pathlib.Path(__file__).resolve().parents[2] / "pyproject.toml"
    text = project.read_text(encoding="utf-8")

    assert '[project.scripts]\nzoid6 = "zoid6.sysop:main"\nzoid6d = "zoid6.main:main"' in text
    assert '"bin/zoid6"' not in text
    assert '"bin/zoid6d"' not in text
