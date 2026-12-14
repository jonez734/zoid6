import os
import sys

from zoid6.api.handler import get_bundled_config_path


_CONFIG_FILE_ENV = "ZOID6_CONFIG"
_DEFAULT_ROUTER = "zoid6.api.handler.MessageRouter"


def _resolve_config_path() -> str:
    """The zoid6 configuration: $ZOID6_CONFIG when set, otherwise the packaged zoid6.json.

    Nothing is read from /etc. The packaged file ships with the module.
    """
    override = os.environ.get(_CONFIG_FILE_ENV)
    if override:
        return override
    return get_bundled_config_path()


def _install_databasename(argv) -> str:
    """The database zoid6 --install works on: --databasename from the command line, then ZOID6_DATABASE, then zoid6."""
    for i, token in enumerate(argv):
        if token == "--databasename" and i + 1 < len(argv):
            return argv[i + 1]
        if token.startswith("--databasename="):
            return token.split("=", 1)[1]
    return os.environ.get("ZOID6_DATABASE", "zoid6")


def _run_zoid6_install() -> int:
    """zoid6 --install: superuser-gated, after bed's install, creates zoid6_bank and issues the pool. 0 on success."""
    import argparse

    from bbsengine6 import database
    from zoid6 import install_bank

    args = argparse.Namespace(debug=False, databasename=_install_databasename(sys.argv[1:]))
    pool = database.getpool(args, dbname=args.databasename)
    with database.connect(args, pool=pool) as conn:
        result = install_bank.run_install(args, conn=conn, pool=pool)
    return 0 if result.get("success") else 1


def main() -> None:
    # Answer --version here, before bed's parser sees argv, so the output is
    # zoid6's version rather than bed's.
    if "--version" in sys.argv[1:]:
        from zoid6._version import __version__ as zoid6_version

        print(f"zoid6 {zoid6_version}")
        return

    # zoid6 --install is zoid6's own install (the per-app bank pool). It is not bed's, so it is answered here.
    if "--install" in sys.argv[1:]:
        sys.exit(_run_zoid6_install())

    config_path = _resolve_config_path()
    sys.argv = [
        sys.argv[0],
        "--config",
        config_path,
        "--router",
        _DEFAULT_ROUTER,
        *sys.argv[1:],
    ]
    from bed.main import main as _bed_main

    _bed_main()
