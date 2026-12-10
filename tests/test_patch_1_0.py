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


# ---------------------------------------------------------------------------------------------- builder rules
from unittest import mock

from exilegen import patch
from exilegen.builder import mechgraph


def _rules(v):
    return mock.patch.dict(os.environ, {"EXG_GAME_RULES": v})


def test_rules_default_to_1_0_and_data_is_pre_1_0():
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop("EXG_GAME_RULES", None)
        assert patch.is_1_0_rules()
        assert patch.data_tree_version() == "0_5"
        assert patch.data_is_pre_1_0()
    with _rules("0.5"):
        assert not patch.data_is_pre_1_0()
        assert patch.graph_weight("enemy:Bleeding") == 1.0


def test_latest_tree_version_picks_newest_poe2_tree(tmp_path):
    for v in ("0_4", "0_5", "1_0", "3_25"):
        d = tmp_path / "TreeData" / v
        d.mkdir(parents=True)
        (d / "tree.json").write_text("{}")
    assert patch.latest_tree_version(str(tmp_path)) == "1_0"
    assert patch.latest_tree_version(None) == "0_5"


def test_data_version_follows_the_tree_cache(tmp_path):
    p = tmp_path / "tree.json"
    p.write_text(json.dumps({"tree_version": "1_0"}))
    with _rules("1.0"):
        assert not patch.data_is_pre_1_0(str(p))


def test_graph_weights_follow_1_0():
    with _rules("1.0"):
        assert patch.graph_weight("enemy:Bleeding") > 1.0
        assert patch.graph_weight("crit") < 1.0
        assert patch.graph_weight("volatility") == 0.0
        assert patch.graph_weight("enemy:Shocked") == 1.0


def test_ascendancy_node_status():
    with _rules("1.0"):
        assert patch.asc_node_status("Blood Mage", "Gore Spike") == "removed"
        assert patch.asc_node_status("Infernalist", "Pyromantic Pact") == "reworked"
        assert patch.asc_node_status("Disciple of Varashta", "Ruzhan's Trap") == "reworked"
        assert patch.asc_node_status("Stormweaver", "Strike Twice") is None


def test_mechgraph_drops_removed_ascendancy_nodes():
    with _rules("1.0"):
        g = mechgraph.MechGraph()
        assert "asc:Blood Mage:Gore Spike" not in g.entities
        assert "Infernalist:Bringer of Flame" in g.dropped_1_0
        assert g.entities["asc:Infernalist:Pyromantic Pact"].meta.get("patch") == "reworked"
        assert g.spec.get("volatility", 0.0) == 0.0
    with _rules("0.5"):
        g = mechgraph.MechGraph()
        assert "asc:Blood Mage:Gore Spike" in g.entities


def test_mechgraph_bleed_outranks_its_0_5_weight():
    with _rules("0.5"):
        s05 = mechgraph.MechGraph().spec["enemy:Bleeding"]
    with _rules("1.0"):
        s10 = mechgraph.MechGraph().spec["enemy:Bleeding"]
    # the weight, give or take the entity count (removed ascendancy notables shift specificity slightly)
    assert abs(s10 / s05 - patch.rules()["graph_token_weights"]["enemy:Bleeding"]["w"]) < 0.01


def test_tree_audit_and_flags():
    lines = ["15% increased Critical Hit Chance for Spells", "20% increased Critical Hit Chance",
             "Enemies Blinded by you have 20% reduced Critical Hit Chance", "15% chance to inflict Bleeding on Hit",
             "+1 to Maximum Power Charges", "10% increased maximum Life"]
    a = patch.tree_audit(lines)
    assert a == {"crit_from_tree": 2, "chance_to_poison_or_bleed_from_tree": 1, "max_charges_from_tree": 1}
    # crit nodes only matter for a build that crits; bleed chance only for a build that bleeds
    assert patch.flags_from_audit(a, {"stats": {"CritChance": 5, "BleedChance": 0}}) == ["max_charges_from_tree"]
    assert set(patch.flags_from_audit(a, {"stats": {"CritChance": 40, "BleedChance": 25}})) == {
        "crit_from_tree", "chance_to_poison_or_bleed_from_tree", "max_charges_from_tree"}


def test_record_flags_rank_as_unverified():
    sk = {"main_skill": "Spark", "supports": ["Ambush"], "ascendancy": "Infernalist",
          "ascendancy_nodes": ["Pyromantic Pact"], "keystones": ["Pain Attunement"], "uniques": [{"name": "Dead Ringer"}]}
    with _rules("1.0"):
        fl = patch.record_flags(sk, {"stats": {}}, {"max_charges_from_tree": 1})
        assert all(f.startswith("unverified:pre1_0:") for f in fl)
        assert {f.split(":")[-1] for f in fl} == {"uses_removed_or_renamed_gem", "uses_renamed_unique",
                                                 "uses_reworked_ascendancy_node", "uses_reworked_keystone",
                                                 "max_charges_from_tree"}
        assert patch.display_name("Ambush") == "Ambush (1.0: Find Weakness)"
    with _rules("0.5"):
        assert patch.record_flags(sk, {}, {"max_charges_from_tree": 1}) == []


def test_archive_ranks_pre_1_0_builds_below_verified(tmp_path):
    from exilegen.builder.archive import Archive, Entry
    from exilegen.builder.contracts import BuildResult, Skeleton
    arch = Archive(str(tmp_path))
    sk = Skeleton(id="x1", cls="Witch", ascendancy="Infernalist", main_skill="Fireball", supports=["Ambush"])
    res = BuildResult(skeleton=sk, ok=True, code="abc",
                      score={"feasible": True, "objective": 10.0, "dps_honest": 1000, "flags": []},
                      tree_audit={"max_charges_from_tree": 1, "tree_version": "0_5"})
    with _rules("1.0"):
        rec = arch.make_record(res)
    assert rec["patch"]["tree_version"] == "0_5"
    assert "unverified:pre1_0:max_charges_from_tree" in rec["score"]["flags"]
    assert Entry(rec).tier == 1


def test_poison_chance_flag_needs_real_ailment_damage():
    a = {"chance_to_poison_or_bleed_from_tree": 3}
    small = {"stats": {"PoisonChance": 44, "PoisonDPS": 100, "CombinedDPS": 10000}}
    big = {"stats": {"PoisonChance": 44, "PoisonDPS": 3000, "CombinedDPS": 10000}}
    assert patch.flags_from_audit(a, small) == []
    assert patch.flags_from_audit(a, big) == ["chance_to_poison_or_bleed_from_tree"]
