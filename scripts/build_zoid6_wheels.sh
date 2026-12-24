#!/bin/sh
# HELPER -- run by `deploy zoid6.wheels` (deploytool), not by hand.
#
# build_zoid6_wheels.sh: build the five zoid6 install wheels from git HEAD, then rewrite the manifest.
#
# Each package is exported from its HEAD into a scratch directory (so uncommitted work and generated
# _version.py files never leak into a build), stamped with scripts/next_version.sh, and built as a
# wheel into the staging directory. zoid6-wheels.txt is then rewritten to name exactly those wheels,
# and wheels in the staging directory that the manifest no longer lists are removed.
#
# Usage: build_zoid6_wheels.sh [STAGE_DIR]     (default: the meta-repo's dist-wheels)
# Needs: git, python3 with the 'build' module, and the meta-repo scripts/next_version.sh.
set -eu

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
STAGE="${1:-$ROOT/dist-wheels}"
VERSION_SCRIPT="$ROOT/scripts/next_version.sh"
WORK="$(mktemp -d "${TMPDIR:-$HOME}/zoid6-build.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

# name | source dir in the repo | version prefix | version file (relative to the source dir)
# The prefixes are each package's version line; bump them here when a package starts a new line.
BUILDS="
bed|bed|0.6.0.dev|src/bed/_version.py
bbsengine6|bbsengine6/py|0.5.1.dev|src/bbsengine6/_version.py
casino|casino|0.5.1.dev|src/casino/_version.py
zoid6|zoid6/src|0.6.0.dev|zoid6/_version.py
letteredolive|letteredolive/src|0.1.1.dev|shell/_version.py
playingcarddata|playingcarddata|0.1.0|-
"

[ -x "$VERSION_SCRIPT" ] || { echo "build: $VERSION_SCRIPT not found" >&2; exit 1; }
mkdir -p "$STAGE"

echo "$BUILDS" | while IFS='|' read -r name src prefix vfile; do
    [ -n "$name" ] || continue
    if [ "$vfile" = "-" ]; then
        # Fixed-version packages (currently playingcarddata) are deferred:
        # retain their existing staged wheel instead of rebuilding it or
        # asking next_version.sh to allocate an already-used version.
        fixed_wheel="$STAGE/$name-$prefix-py3-none-any.whl"
        if [ -f "$fixed_wheel" ]; then
            echo "reusing deferred fixed-version wheel $(basename "$fixed_wheel")"
            continue
        fi
        echo "build: fixed-version wheel $fixed_wheel is missing; deferred package cannot be rebuilt" >&2
        exit 1
    fi
    repo="$(echo "$src" | cut -d/ -f1)"
    sub="${src#"$repo"}"; sub="${sub#/}"
    out="$WORK/$name"
    mkdir -p "$out/export" "$out/wheel"
    # Export the whole repo: some builds read files beside the package (letteredolive's setup.py reads
    # ../bin), so a subdirectory export is not enough. The package is built from its source dir.
    # The repo is owned by opencode; the build may run as another account (zoid6, jam). Trust this one path
    # for this command only, so no global git config is needed for the build to read it.
    git -c safe.directory="$ROOT/$repo" -C "$ROOT/$repo" archive HEAD | tar -x -C "$out/export"
    pkg="$out/export/$sub"
    version="$("$VERSION_SCRIPT" "$prefix" "$STAGE")"
    # Write every name a package's build reads: bed/bbsengine6/zoid6 use __version__, casino uses
    # version (pyproject attr casino._version.version). Writing only __version__ removed casino's
    # `version` and broke its build.
    # A vfile of "-" means the package's version is fixed in its pyproject.toml; nothing is stamped.
    if [ "$vfile" != "-" ]; then
        printf '__version__ = "%s"\n__datestamp__ = "%s"\nversion = "%s"\ndatestamp = "%s"\n' \
            "$version" "$version" "$version" "$version" > "$pkg/$vfile"
    fi
    # The shell's version line also prints githash (lib.version_line), so the shell's stamp carries it.
    if [ "$name" = "letteredolive" ]; then
        # Same safe.directory trust as the archive above: the repo is opencode-owned and the build may run as zoid6.
        printf 'githash = "%s"\n' "$(git -c safe.directory="$ROOT/$repo" -C "$ROOT/$repo" rev-parse HEAD | cut -c1-16)" >> "$pkg/$vfile"
    fi
    ( cd "$pkg" && python3 -m build --wheel --outdir "$out/wheel" >"$out/build.log" 2>&1 ) \
        || { echo "build: $name failed; see $out/build.log" >&2; cat "$out/build.log" >&2; exit 1; }
    whl="$(ls "$out/wheel"/*.whl)"
    cp "$whl" "$STAGE/"
    echo "built $(basename "$whl")"
done

# Rewrite the manifest to exactly the wheels just built, in package order.
MANIFEST="$STAGE/zoid6-wheels.txt"
{
    echo "# The wheels the zoid6 venv installs: one per package. Rewritten by build_zoid6_wheels.sh."
    echo "$BUILDS" | while IFS='|' read -r name src prefix vfile; do
        [ -n "$name" ] || continue
        ls -t "$STAGE/$name"-*.whl | head -1 | xargs -n1 basename
    done
} > "$MANIFEST.new"
# The manifest may already exist and be read-only to this user (it is group-shared). Replace it
# explicitly with -f, and keep it group-writable so the next run can replace it too.
[ -e "$MANIFEST" ] && chmod g+w "$MANIFEST" 2>/dev/null || true
mv -f "$MANIFEST.new" "$MANIFEST"
chmod 0664 "$MANIFEST" 2>/dev/null || true
echo "manifest: $MANIFEST"
cat "$MANIFEST"

# Prune: a wheel in the staging directory that the manifest does not list is never installed, so it
# is removed. This keeps the staging directory to the current build.
listed="$(grep -v '^#' "$MANIFEST")"
for w in "$STAGE"/*.whl; do
    [ -e "$w" ] || continue
    name="$(basename "$w")"
    case "
$listed
" in *"
$name
"*) ;; *) rm -f "$w"; echo "pruned $name" ;; esac
done

# Copy the install scripts into the stage from the meta-repo's scripts/ directory. dist-wheels is a copy
# target, never the source: a hand-copied installer went stale once and reinstalled a bug.
for script in INSTALL-zoid6-venv.sh sync-zoid6-wheels.sh; do
    # install -m sets the mode on the new file in one step. A separate chmod would fail when the stage file
    # is owned by another user, which is the case when a different account runs the build.
    install -m 0755 "$ROOT/scripts/$script" "$STAGE/$script" || { echo "build: cannot stage $script into $STAGE" >&2; exit 1; }
done
