"""zoid6 --install: create zoid6_bank and issue the install pool, once.

Order of checks, each refusal before any write:
  1. the connecting role is a superuser (bbsengine6 checksuperuser);
  2. bed is installed (bed --install ran first; bed.startup.verify_install);
  3. the pool is issued to zoid6_bank through BankService.issue, as a sysop.

The pool and the per-app amounts live in zoid6's own config (bank_accounts in zoid6.json), not in bed's. zoid6's share
is the pool minus what the apps are given. A rerun issues nothing more: the issue is skipped when zoid6_bank already
holds a balance.
"""

from __future__ import annotations

import json
from typing import Any

from bbsengine6 import bank, io
from bbsengine6.backend import checksuperuser

from . import bank_allocation

POOL_REASON = "zoid6 install: initial pool"


def bank_service(args: Any):
    return bank.BankService(args)


def bed_installed(args: Any, **kwargs: Any) -> bool:
    from bed.startup import verify_install

    return bool(verify_install(args))


def pool_allocation() -> dict:
    """The install pool and per-app amounts, from zoid6's config."""
    return bank_allocation.load()


def share_for_zoid6(alloc: dict) -> int:
    """zoid6's own balance: the pool minus what the apps are given."""
    return int(alloc["pool"]) - sum(int(v) for v in alloc["apps"].values())



def pool_already_issued(*, conn) -> bool:
    """True when the install has issued the pool before: its initial-pool issue row exists on zoid6_bank."""
    from bbsengine6 import database

    with database.cursor(conn) as cur:
        cur.execute(
            "select exists (select 1 from bank.__transaction t join bank.__account a on a.id = t.accountid "
            "where a.moniker = 'zoid6_bank' and t.transactiontype = 'issue' and t.description = %s)",
            (POOL_REASON,),
        )
        return bool(cur.fetchone()["exists"])

def run_install(args: Any, **kwargs: Any) -> dict:
    conn = kwargs.get("conn")
    pool = kwargs.get("pool")

    if checksuperuser.main(args, conn=conn, pool=pool) is not True:
        io.echo("zoid6 --install: connecting role is not a superuser", level="error")
        return {"success": False, "message": "not a superuser"}

    if not bed_installed(args, conn=conn, pool=pool):
        io.echo("zoid6 --install: bed is not installed; run 'bed --install' first", level="error")
        return {"success": False, "message": "bed --install has not run"}

    alloc = pool_allocation()
    svc = bank_service(args)
    # Issued once. The marker is the install's issue row, not the balance: the apps and the sawmill draw the pool down, so a low
    # balance is not a shortfall, and re-issuing would create money on every run.
    if pool_already_issued(conn=conn):
        io.echo("zoid6 --install: the pool was already issued; nothing issued", level="ok")
        return {"success": True, "skipped": True, "message": "already issued"}

    # issue() credits existing accounts only, so zoid6_bank is created here (zero balance) before the pool is issued.
    svc.account.get_or_create("zoid6_bank", 0)
    result = svc.issue("zoid6", int(alloc["pool"]), POOL_REASON, sysop=True)
    if not result.get("success"):
        io.echo(f"zoid6 --install failed: {result.get('message')}", level="error")
        return {"success": False, "message": result.get("message", "issue failed")}

    io.echo(f"zoid6 --install complete: pool {alloc['pool']} issued to zoid6_bank", level="ok")
    return {"success": True, "message": "pool issued", "zoid6_share": share_for_zoid6(alloc)}
