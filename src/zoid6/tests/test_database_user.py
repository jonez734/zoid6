"""zoid6.json names the database user the daemon connects as: zoid6 (not bed).

The daemon's database user comes from its config's database.user. zoid6 is the daemon, so its config names
zoid6. A grant to the database role that actually connects is what lets a join seat a player.
"""

import json
import pathlib

import pytest

CONFIG = pathlib.Path(__file__).resolve().parents[1] / "data" / "zoid6.json"


@pytest.mark.unit
def test_zoid6_json_names_zoid6_as_the_database_user():
    db = json.loads(CONFIG.read_text(encoding="utf-8")).get("database", {})
    assert db.get("user") == "zoid6"


@pytest.mark.unit
def test_zoid6_json_does_not_name_bed_as_the_database_user():
    db = json.loads(CONFIG.read_text(encoding="utf-8")).get("database", {})
    assert db.get("user") != "bed"
