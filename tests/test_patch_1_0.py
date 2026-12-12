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

import pytest

from exilegen import patch
from exilegen.builder import mechgraph


def _rules(v):
    return mock.patch.dict(os.environ, {"EXG_GAME_RULES": v})


@pytest.fixture
def tree_0_5(tmp_path, monkeypatch):
    """Pretend the builder caches are still on the 0.5 tree (the pre-1.0 rules only apply there)."""
    p = tmp_path / "tree.json"
    p.write_text(json.dumps({"tree_version": "0_5"}))
    monkeypatch.setattr(patch, "TREE_CACHE", str(p))
    return p


def test_cache_is_on_the_1_0_tree():
    assert patch.data_tree_version() == "1_0"
    assert not patch.data_is_pre_1_0()


def test_rules_default_to_1_0_and_data_is_pre_1_0(tree_0_5):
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
        # removed notables are gone: dropped by the rules on a 0.5 tree, absent from the 1.0 tree itself
        assert "asc:Blood Mage:Gore Spike" not in g.entities
        assert "asc:Infernalist:Bringer of Flame" not in g.entities
        assert g.entities["asc:Infernalist:Pyromantic Pact"].meta.get("patch") == "reworked"
        assert g.spec.get("volatility", 0.0) == 0.0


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


def test_record_flags_rank_as_unverified(tree_0_5):
    sk = {"main_skill": "Spark", "supports": ["Ambush"], "ascendancy": "Infernalist",
          "ascendancy_nodes": ["Pyromantic Pact"], "keystones": ["Pain Attunement"], "uniques": [{"name": "Dead Ringer"}]}
    with _rules("1.0"):
        fl = patch.record_flags(sk, {"stats": {}}, {"max_charges_from_tree": 1})
        assert all(f.startswith("unverified:pre1_0:") for f in fl)
        assert {f.split(":")[-1] for f in fl} == {"uses_removed_or_renamed_gem", "uses_renamed_unique",
                                                 "uses_reworked_ascendancy_node", "uses_reworked_keystone",
                                                 "max_charges_from_tree", "uses_1_0_nerfed_piece"}
        assert patch.display_name("Ambush") == "Ambush (1.0: Find Weakness)"
    with _rules("0.5"):
        assert patch.record_flags(sk, {}, {"max_charges_from_tree": 1}) == []


def test_archive_ranks_pre_1_0_builds_below_verified(tmp_path, tree_0_5):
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


# ---------------------------------------------------------------------------------------------- 1.0 creator learnings
def test_nerfed_piece_flags_skills_nodes_and_meta_ids():
    with _rules("1.0"):
        assert patch.nerfed_piece({"main_skill": "WhirlingAssaultPlayer"}) == "Whirling Assault"
        assert patch.nerfed_piece({"main_skill": "Arc", "trigger": {"meta": "MetaCastOnCritPlayer"}}) == "Cast on Critical"
        assert patch.nerfed_piece({"main_skill": "Arc", "ascendancy": "Gemling Legionnaire",
                                   "ascendancy_nodes": ["Advanced Gemology"]}) == "Advanced Gemology"
        assert patch.nerfed_piece({"main_skill": "Arc"}) is None
        assert "uses_1_0_nerfed_piece" in patch.skeleton_flags({"main_skill": "Grim Pillars"})
        # Ice Shot's fixed 7 shards are a changed value, not a dead archetype (11 Dec tier lists)
        assert patch.nerfed_piece({"main_skill": "Ice Shot"}) is None
    with _rules("0.5"):
        assert patch.nerfed_piece({"main_skill": "Grim Pillars"}) is None


def test_support_prior_puts_skill_links_before_staples():
    with _rules("1.0"):
        p = patch.support_prior("Lightning Arrow")
        assert p[:2] == ["innervate", "elemental armament"]
        assert "magnified area" in p and len(p) == len(set(p))
        assert patch.support_prior("Unknown Skill")[0] == "magnified area"
        assert patch.support_prior_reserve() > 0
    with _rules("0.5"):
        assert patch.support_prior("Lightning Arrow") == [] and patch.support_prior_reserve() == 0


def test_creator_weights_shift_towards_poison_exposure_freeze():
    with _rules("1.0"):
        assert patch.graph_weight("enemy:Poisoned") == 1.5
        assert patch.graph_weight("enemy:Exposed") == 1.3
        assert patch.graph_weight("enemy:Frozen") == 1.4
        # bleed-chance supports removed (11 Dec): bleed no longer outranks poison
        assert patch.graph_weight("enemy:Bleeding") < patch.graph_weight("enemy:Poisoned")
        assert patch.graph_weight("block") > 1 and patch.graph_weight("flask") > 1


def test_floors_1_0_only_move_targets():
    from exilegen.scoring import floors as F
    hard = lambda fs: [(f.id, f.value, f.mode) for f in fs if f.tier == "hard"]
    assert hard(F.FLOORS_1_0) == hard(F.DEFAULT_FLOORS)
    t = {f.id: f for f in F.FLOORS_1_0}
    assert t["res_chaos_target"].value == 60 and t["mitigation_target"].value == 2
    assert {"res_overcap_target", "ci_es_target"} <= set(t)
    with _rules("1.0"):
        assert [f.id for f in F.default_floors()] == [f.id for f in F.FLOORS_1_0]
    with _rules("0.5"):
        assert [f.id for f in F.default_floors()] == [f.id for f in F.DEFAULT_FLOORS]


def test_ci_es_and_overcap_metrics():
    from exilegen.scoring import floors as F
    from exilegen.scoring.adapter import BuildView
    doc = {"stats": {"EnergyShield": 4000, "FireResistOverCap": 30, "ColdResistOverCap": 5, "LightningResistOverCap": 12},
           "keystones": [{"name": "Chaos Inoculation"}]}
    bv = BuildView(doc, None, "pinnacle_v1")
    assert F.m_ci_es(bv) == 4000 and F.m_ele_overcap(bv) == 5
    assert F.m_ci_es(BuildView({"stats": {"EnergyShield": 10}}, None, "pinnacle_v1")) == float("inf")


def test_unarmed_skills_accept_no_weapon():
    from exilegen.builder import catalog
    assert catalog.weapon_ok({"types": ["Attack"], "weapon_types": ["None"]}, "Unarmed")
    assert not catalog.weapon_ok({"types": ["Attack"], "weapon_types": ["Bow"]}, "Unarmed")


def test_poison_chance_flag_needs_real_ailment_damage():
    a = {"chance_to_poison_or_bleed_from_tree": 3}
    small = {"stats": {"PoisonChance": 44, "PoisonDPS": 100, "CombinedDPS": 10000}}
    big = {"stats": {"PoisonChance": 44, "PoisonDPS": 3000, "CombinedDPS": 10000}}
    assert patch.flags_from_audit(a, small) == []
    assert patch.flags_from_audit(a, big) == ["chance_to_poison_or_bleed_from_tree"]


# ---------------------------------------------------------------------------------------------- official 1.0 uniques
def test_official_uniques_1_0_loaded():
    from exilegen import patch
    u = patch.official_uniques_1_0()
    assert len(u) >= 22
    assert u["Kaom's Roots"]["status_1_0"] == "new"
    assert u["Benevolence"]["renamed_from"] == "Keeper's Oblation"
    assert any(s["name"] == "Beetle Swarm" for s in u["Beetlebite"]["granted_skills"])
    for r in u.values():
        assert r["base"] and r["explicit_mods"], r["name"]
        assert not any("[" in m for m in r["explicit_mods"]), r["name"]   # wiki-style tags stripped


def test_reworked_unique_flag():
    from exilegen import patch
    assert patch.reworked_unique("Alpha's Howl")["base"] == "Plumed Cap"
    assert patch.reworked_unique("Keeper's Oblation")["name"] == "Benevolence"
    assert patch.reworked_unique("Kaom's Roots") is None          # new in 1.0, not in PoB 0.5
    assert patch.reworked_unique("The Anvil") is None
    assert "uses_reworked_unique" in patch.skeleton_flags({"uniques": [{"name": "Thunderstep"}]})
    assert "uses_reworked_unique" not in patch.skeleton_flags({"uniques": ["The Anvil"]})
