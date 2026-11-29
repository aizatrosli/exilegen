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
    assert "kit" in graphx.CHAIN_KINDS and "combo" in graphx.CHAIN_KINDS
