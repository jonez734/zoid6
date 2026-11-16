"""zoid6.json names the database login role the daemon connects as: bed_zoid6.

The daemon's database user comes from its config's database.user. The role that logs in is bed_zoid6 (the
connections in pg_stat_activity); zoid6 is a non-login role, so naming it made every connection fail with "role
zoid6 is not permitted to log in". The grants the daemon needs are made to bed_zoid6.
"""

import json
import pathlib

import pytest

CONFIG = pathlib.Path(__file__).resolve().parents[1] / "data" / "zoid6.json"


@pytest.mark.unit
def test_zoid6_json_names_bed_zoid6_as_the_database_user():
    db = json.loads(CONFIG.read_text(encoding="utf-8")).get("database", {})
    assert db.get("user") == "bed_zoid6"


@pytest.mark.unit
def test_zoid6_json_does_not_name_a_non_login_role():
    db = json.loads(CONFIG.read_text(encoding="utf-8")).get("database", {})
    assert db.get("user") != "zoid6"
