"""zoid6's build table and its wheel resolver agree on each package's version line.

The build stamps wheels with a package's line (scripts/build_zoid6_wheels.sh); the deploy resolves the newest wheel on
that line (scripts/resolve_wheels.py). If the two disagree, a deploy installs an old wheel or none at all.
"""

import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]
BUILD = ROOT / "scripts" / "build_zoid6_wheels.sh"
RESOLVER = ROOT / "scripts" / "resolve_wheels.py"


def _build_lines():
    text = BUILD.read_text(encoding="utf-8")
    block = text.split('BUILDS="', 1)[1].split('"', 1)[0]
    lines = {}
    for row in block.strip().splitlines():
        name, _src, prefix, _ver = row.split("|")
        lines[name] = prefix
    return lines


def _resolver_lines():
    sys.path.insert(0, str(RESOLVER.parent))
    try:
        import resolve_wheels
    finally:
        sys.path.pop(0)
    return dict(resolve_wheels.PREFIXES)


@pytest.mark.unit
@pytest.mark.parametrize("package", ["bed", "bbsengine6", "letteredolive"])
def test_the_resolver_follows_the_build_line(package):
    assert _resolver_lines()[package] == _build_lines()[package]


@pytest.mark.unit
def test_casino_is_on_the_0_5_line():
    assert _build_lines()["casino"] == "0.5.1.dev"
    assert re.match(r"^0\.5\.", _build_lines()["casino"])


@pytest.mark.unit
def test_bed_line_satisfies_postoffice_shared_auth_requirement():
    assert _build_lines()["bed"] == "0.6.0.dev"
    assert _resolver_lines()["bed"] == "0.6.0.dev"


@pytest.mark.unit
def test_zoid6_staged_wheel_matches_its_local_build_line():
    makefile = (ROOT / "src" / "Makefile").read_text(encoding="utf-8")
    assert _build_lines()["zoid6"] == "0.6.0.dev"
    assert "VERSION_PREFIX ?= 0.6.0.dev" in makefile


@pytest.mark.unit
def test_fixed_version_wheels_are_reused_without_rebuild_or_version_allocation():
    source = BUILD.read_text(encoding="utf-8")
    assert 'if [ "$vfile" = "-" ]; then' in source
    assert 'fixed_wheel="$STAGE/$name-$prefix-py3-none-any.whl"' in source
    assert 'if [ -f "$fixed_wheel" ]; then' in source
    assert 'reusing deferred fixed-version wheel' in source
    assert 'fixed-version wheel $fixed_wheel is missing; deferred package cannot be rebuilt' in source
    assert source.index('if [ "$vfile" = "-" ]; then') < source.index('git -c safe.directory=')
