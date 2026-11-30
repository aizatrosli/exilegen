"""Ladder kits and stacked combos (builder/combos.py): the chains the state graph cannot find."""
import pytest

from exilegen.builder import catalog as catmod
from exilegen.builder import combos, graphx, mechgraph


@pytest.fixture(scope="module")
def cat():
    return catmod.load()


@pytest.fixture(scope="module")
def mech(cat):
    return graphx.run({"top": 2000}, cat=cat)["mechanics"]


def _of(mech, kind):
    return [c for c in mech["chains"] if c["kind"] == kind]


def test_the_ladders_own_pairings_are_chains_now(mech):
    kits = {(c["main_name"], u) for c in _of(mech, "kit") for u in c["uniques"]}
    assert {("Twister", "The Taming"), ("Ice Shot", "Cadiro's Gambit")} <= kits
    assert mech["info"]["by_kind"]["kit"] >= 30


def test_a_kit_holds_several_uniques_only_when_they_are_worn_together_and_fit(cat, mech):
    g = mechgraph.MechGraph(cat)
    multi = [c for c in _of(mech, "kit") if len(c["uniques"]) > 1]
    assert multi
    for c in multi:
        assert len(c["uniques"]) <= combos.MAX_KIT
        assert not catmod.slot_conflicts([{"name": u, **g.entities["unique:" + u].meta} for u in c["uniques"]])
        for a in c["uniques"]:
            for b in c["uniques"]:
                assert a == b or combos._worn_together(cat, a, b) >= combos.PAIR_LIFT


def test_a_kit_says_what_the_ladder_shows(mech):
    c = next(c for c in _of(mech, "kit") if c["main_name"] == "Twister" and c["uniques"] == ["The Taming"])
    r = c["kit"]["uniques"][0]
    assert r["n"] >= 30 and r["lift"] >= combos.MIN_LIFT and r["share"] >= combos.MIN_SHARE
    assert "The Taming" in c["thesis"] and str(r["n"]) in c["thesis"]
    assert c["tokens"] == ["ladder:Twister"] and c["score_raw"] == c["fit"]
    assert any(n["id"] == "token:ladder:Twister" and n["group"] == "ladder" for n in mech["nodes"])


def test_a_combo_stacks_chains_that_each_add_something(mech):
    ids = {c["id"]: c for c in mech["chains"]}
    cs = _of(mech, "combo")
    assert len(cs) >= 50
    for c in cs:
        parts = [ids[p["id"]] for p in c["combo"]["chains"]]
        assert 2 <= len(parts) <= combos.MAX_STACK and len({p["main_skill"] for p in parts} | {c["main_skill"]}) == 1
        assert not any(p.get("reaction") or p["kind"] == "combo" for p in parts)
        assert len(c["uniques"]) <= combos.MAX_UNIQUES and len({a for a, _ in c["asc_nodes"]}) <= 1
        assert set(c["tokens"]) == {t for p in parts for t in p["tokens"]}
        assert set(c["uniques"]) == {u for p in parts for u in p["uniques"]}
        assert c["score"] >= max(p["score_raw"] for p in parts) * min(1.0, c["tempo"]["tempo"]) - 1e-6 or c["tempo"]["tempo"] < 1
    assert any(len(c["uniques"]) >= 3 for c in cs)


def test_the_older_chains_keep_their_ids_and_the_missing_items_are_named(mech):
    assert mech["info"]["by_kind"]["reaction"] >= 100 and mech["info"]["by_kind"]["self_feed"] >= 300
    missing = {m["name"] for m in mech["info"]["ladder_kits"]["missing"]}
    assert "Against the Darkness" in missing
    assert {"kit", "combo", "rule"} <= set(graphx.CHAIN_KINDS)


def test_rule_links_read_what_the_state_graph_has_no_word_for(mech):
    rules = _of(mech, "rule")
    pairs = {(c["main_name"], tuple(c["uniques"])) for c in rules}
    assert ("Frostbolt", ("Drillneck",)) in pairs                    # a spell that pierces, with a quiver that counts pierces
    assert ("Frostbolt", ("Drillneck", "Widowhail")) in pairs        # ... and the bow that multiplies the quiver
    assert ("Ice Shot", ("Cadiro's Gambit",)) in pairs
    toks = {c["tokens"][0] for c in rules}
    assert {"pierce", "cooldown", "item:Quiver", "wind", "arrow", "life_cost"} <= toks and any(t.startswith("level:") for t in toks)
    for c in rules:
        assert len(c["evidence"]) == 2 and c["uniques"] and c["rule"]["say"]
        assert not c["main_name"].startswith("Herald")
    # a quiver is multiplied only for a skill that uses it: a bow attack, or one a rule already pairs with it
    for c in rules:
        if c["tokens"] == ["item:Quiver"]:
            assert "Widowhail" in c["uniques"]
    assert any(n["id"] == "token:pierce" and n["group"] == "rule" for n in mech["nodes"])


def test_rule_combos_are_added_without_changing_the_others(cat, mech):
    cs = _of(mech, "combo")
    with_rule = [c for c in cs if any(p["kind"] == "rule" for p in c["combo"]["chains"])]
    assert len(with_rule) >= 20 and len(cs) - len(with_rule) >= 90
    assert combos.skill_fits({"id": "x", "types": ["Projectile"], "description": "Pierces enemies", "stat_ids": []},
                             {"types_all": ["Projectile"], "text": "pierc"})
    assert not combos.skill_fits({"id": "x", "types": ["Spell"], "description": "", "stat_ids": []}, {"cooldown_min": 2.0}, {})


def test_every_chain_in_the_pool_can_be_made_into_a_skeleton(cat, mech):
    kept, why = combos.buildable(mech["chains"], cat)
    assert len(kept) == len(mech["chains"]) and not why
    assert sum(mech["info"]["ladder_kits"]["not_buildable_base"].values()) > 100    # ... and the dropped are counted
