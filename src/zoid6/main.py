import json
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
    """Resolve the install database: CLI, ZOID6_DATABASE, config, then zoid6."""
    for i, token in enumerate(argv):
        if token in ("--databasename", "--database") and i + 1 < len(argv):
            return argv[i + 1]
        if token.startswith(("--databasename=", "--database=")):
            return token.split("=", 1)[1]
    env_database = os.environ.get("ZOID6_DATABASE")
    if env_database:
        return env_database
    with open(_resolve_config_path(), encoding="utf-8") as f:
        config = json.load(f)
    database_config = config.get("database", {}) if isinstance(config, dict) else {}
    configured_database = database_config.get("name") if isinstance(database_config, dict) else None
    if isinstance(configured_database, str) and configured_database.strip():
        return configured_database.strip()
    return "zoid6"


def _run_zoid6_install() -> int:
    """zoid6d --install: issue zoid6's database pool after bed's install."""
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

    # zoid6d --install is zoid6's database pool install; zoid6 is the sysop wheel/ACL command.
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
