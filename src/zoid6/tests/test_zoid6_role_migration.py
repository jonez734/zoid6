"""The NOINHERIT Bed daemon role gets the password-verifier column ACL."""

from pathlib import Path
import re


SQL = Path(__file__).resolve().parents[1] / "sql" / "zoid6_role_migration.sql"


def test_bed_zoid6_gets_only_required_member_view_columns():
    source = SQL.read_text(encoding="utf-8")
    assert re.search(
        r"grant\s+select\s*\(\s*moniker\s*,\s*password\s*\)\s+"
        r"on\s+engine\.member\s+to\s+bed_zoid6\s*;",
        source,
        re.IGNORECASE,
    )
