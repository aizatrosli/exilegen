"""1.0.0 data: removed gems are never offered, renames are recorded, the profile drops the Interlude reward."""
import json
import os

from exilegen.builder import catalog

ROOT = os.path.join(os.path.dirname(__file__), "..", "exilegen")


def test_removed_1_0_gems_are_blocked():
    for g in ("Inexorable Critical I", "Pinpoint Critical", "Volatility", "Bleed I", "Poison III", "Fire Penetration"):
        assert catalog.is_removed_gem(g), g
    # renamed, not removed
    assert not catalog.is_removed_gem("Rapid Attacks III")
    assert not catalog.is_removed_gem("Ambush")


def test_renames_recorded():
    r = catalog.removed()["renamed_1_0"]
    assert r["gems"]["Ambush"] == "Find Weakness"
    assert r["uniques"]["Dead Ringer"] == "Graveturn Bell"


def test_profiles_drop_seven_pillars():
    prof = json.load(open(os.path.join(ROOT, "data", "profiles.json")))["profiles"]
    for name in ("pinnacle_v1", "mapping_v1"):
        assert not any("Seven Pillars" in k for k in prof[name].get("default_config", {})), name


def test_game_1_0_constants():
    g = json.load(open(os.path.join(ROOT, "data", "game_1_0.json")))
    m = g["mechanics"]
    assert m["poison"]["base_duration_s"]["new"] == 4
    assert m["charms"]["max_slots"]["new"] == 6
    assert set(g["new_classes"]) == {"Duelist", "Shadow"}
