"""Which game version the builder targets, and the 1.0 rules it applies to code we own.

Two versions matter and they can differ for a while:

  game version   the rules of the live game. Default "1.0" (PoE2 1.0.0, 11 Dec 2026). Set EXG_GAME_RULES=0.5
                 to reproduce a pre-1.0 run.
  data version   the PoB data the engine and the builder caches were built from: the passive tree version in
                 builder/data/tree.json ("0_5" until PoB ships the 1.0 tree).

PoB's numbers are never hand-patched (docs/patch-1.0.md). What this module changes is the builder's own logic,
from exilegen/data/game_1_0.json "builder_rules":

  graph_weight(token)       1.0 value of a mechanics-graph token (Bleed, Poison, Exposure up; crit, charges down)
  asc_node_status(a, n)     "removed" | "reworked" | None for an ascendancy notable
  energy_rules()            Energy model constants (threshold share cap, ignite share)
  tree_audit(lines, stats)  pre-1.0 flags for a build whose tree is still the 0.5 tree
  nerfed_piece(sk)          the first skill / ascendancy node / unique the 1.0 patch nerfed beyond PoB 0.5 data
  support_prior(skill)      support base names the synth beam always considers for a main skill
  record_flags(...)         every pre-1.0 flag for an archived build
  official_uniques_1_0()    uniques GGG published with full 1.0 text (data/uniques_1_0.jsonl, fullrelease page)
  reworked_unique(name)     the 1.0 record of a PoB 0.5 unique whose text changed in 1.0, or None

When PoB ships the 1.0 tree and the caches are rebuilt from it (catalog --pob), data_is_pre_1_0() turns False
and the pre-1.0 flags stop: nothing else needs to change.
"""
from __future__ import annotations

import glob
import json
import os
import re
from functools import lru_cache

_HERE = os.path.dirname(os.path.abspath(__file__))
GAME_FILE = os.path.join(_HERE, "data", "game_1_0.json")
UNIQUES_1_0_FILE = os.path.join(_HERE, "data", "uniques_1_0.jsonl")
TREE_CACHE = os.path.join(os.environ.get("EXG_BUILDER_DATA") or os.path.join(_HERE, "builder", "data"), "tree.json")
FLAG_PREFIX = "unverified:pre1_0:"

# PoB 0.5-era energy constants (the model before 1.0)
ENERGY_0_5 = {"threshold_share_cap": float("inf"), "ignite_share_of_hit": 0.8}


def _vkey(v: str) -> tuple:
    try:
        return tuple(int(x) for x in str(v).replace(".", "_").split("_"))
    except ValueError:
        return (-1,)


def game_rules() -> str:
    """The game version whose rules the builder applies: "1.0" (default) or "0.5"."""
    return os.environ.get("EXG_GAME_RULES", "1.0").strip() or "1.0"


def is_1_0_rules() -> bool:
    return _vkey(game_rules()) >= (1, 0)


@lru_cache(maxsize=1)
def game() -> dict:
    return json.load(open(GAME_FILE, encoding="utf-8"))


def rules() -> dict:
    return game().get("builder_rules", {})


# ---------------------------------------------------------------------------------------------- tree version
def latest_tree_version(pob_root: str | None, default: str = "0_5") -> str:
    """Newest PoE2 tree PoB ships (TreeData/<v>/tree.json), or EXG_TREE_VERSION when set.
    PoE2 versions only: the poe1-style "3_xx" folders are ignored."""
    env = os.environ.get("EXG_TREE_VERSION")
    if env:
        return env
    if not pob_root:
        return default
    found = [os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(pob_root, "TreeData", "*", "tree.*"))]
    found = [v for v in found if _vkey(v) != (-1,) and _vkey(v)[0] <= 2]
    return max(found, key=_vkey) if found else default


def data_tree_version(tree_cache: str | None = None) -> str:
    """Tree version the builder caches were built from (tree.json "tree_version"; older caches are 0_5)."""
    p = tree_cache or TREE_CACHE
    try:
        return json.load(open(p, encoding="utf-8")).get("tree_version") or "0_5"
    except (OSError, ValueError):
        return "0_5"


def data_is_pre_1_0(tree_cache: str | None = None) -> bool:
    """True while the builder runs on a pre-1.0 passive tree under 1.0 rules (the pre-1.0 flags apply)."""
    return is_1_0_rules() and _vkey(data_tree_version(tree_cache)) < (1, 0)


# ---------------------------------------------------------------------------------------------- mechanics graph
def graph_weight(token: str) -> float:
    if not is_1_0_rules():
        return 1.0
    w = rules().get("graph_token_weights", {}).get(token)
    return float(w["w"]) if isinstance(w, dict) else 1.0


def graph_reason(token: str) -> str | None:
    if not is_1_0_rules():
        return None
    w = rules().get("graph_token_weights", {}).get(token)
    return w.get("why") if isinstance(w, dict) else None


def asc_node_status(ascendancy: str | None, node: str | None) -> str | None:
    """'removed' | 'reworked' | None. Renamed-only nodes count as reworked (their 0.5 text may not hold)."""
    if not is_1_0_rules() or not node:
        return None
    a = rules().get("ascendancy_nodes", {})
    for status in ("removed", "reworked"):
        if node in (a.get(status, {}).get(ascendancy) or []):
            return status
    if node in (a.get("renamed", {}).get(ascendancy) or {}):
        return "reworked"
    return None


# ---------------------------------------------------------------------------------------------- energy
def energy_rules() -> dict:
    if not is_1_0_rules():
        return dict(ENERGY_0_5)
    e = rules().get("energy", {})
    return {"threshold_share_cap": float(e.get("threshold_share_cap", 1.0)),
            "ignite_share_of_hit": float(e.get("ignite_share_of_hit", 1.0))}


# ---------------------------------------------------------------------------------------------- pre-1.0 flags
@lru_cache(maxsize=1)
def _audit_rx() -> dict:
    return {k: re.compile(v, re.I) for k, v in rules().get("tree_audit", {}).items() if k != "note"}


def tree_audit(lines: list[str]) -> dict[str, int]:
    """{flag: number of allocated-passive stat lines that match it} for the tree_audit patterns."""
    out: dict[str, int] = {}
    for ln in lines or []:
        for k, rx in _audit_rx().items():
            if rx.search(ln):
                out[k] = out.get(k, 0) + 1
    return out


def _num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _stat(doc: dict, *keys) -> float:
    st = (doc or {}).get("stats") or {}
    off = (doc or {}).get("offence") or {}
    return max([_num(st.get(k)) for k in keys] + [_num(off.get(k[0].lower() + k[1:])) for k in keys])


AILMENT_SHARE_MIN = 0.05   # poison + bleed DPS share of the build's DPS that makes tree inflict chance matter


def _ailment_share(doc: dict) -> float:
    """(PoisonDPS + BleedDPS) / CombinedDPS when PoB reports them; else 1 if the build has any poison or bleed
    chance at all (older stats docs carry only the chances)."""
    st = (doc or {}).get("stats") or {}
    tot = _num(st.get("CombinedDPS"))
    if tot > 0 and ("PoisonDPS" in st or "BleedDPS" in st or "WithPoisonDPS" in st):
        return (_num(st.get("PoisonDPS")) + _num(st.get("BleedDPS"))) / tot
    return 1.0 if _stat(doc, "PoisonChance", "BleedChance") > 0 else 0.0


def flags_from_audit(audit: dict[str, int], doc: dict | None) -> list[str]:
    """Turn tree-audit counts into flags, but only where the tree source matters for this build:
    crit nodes when the build crits (>= 10% crit chance, 2+ crit lines), poison/bleed chance when poison and
    bleed are 5%+ of its DPS, any +max-charge node, anything about Volatility."""
    doc = doc or {}
    out = []
    if audit.get("crit_from_tree", 0) >= 2 and _stat(doc, "CritChance") >= 10:
        out.append("crit_from_tree")
    if audit.get("chance_to_poison_or_bleed_from_tree", 0) >= 1 and _ailment_share(doc) >= AILMENT_SHARE_MIN:
        out.append("chance_to_poison_or_bleed_from_tree")
    if audit.get("max_charges_from_tree", 0) >= 1:
        out.append("max_charges_from_tree")
    if audit.get("relies_on_volatility", 0) >= 1:
        out.append("relies_on_volatility")
    if audit.get("radius_jewel", 0) >= 1:
        out.append("radius_jewel")
    return out


def skeleton_flags(skeleton: dict) -> list[str]:
    """Pre-1.0 flags visible from the skeleton alone: renamed/reworked gems, uniques, ascendancy nodes, keystones."""
    from exilegen.builder import catalog
    sk = skeleton or {}
    ren = catalog.removed().get("renamed_1_0", {})
    out = []
    gems = [sk.get("main_skill"), (sk.get("tags") or {}).get("main_skill_name")] + list(sk.get("supports") or [])
    trig = sk.get("trigger") or {}
    gems += [trig.get("feeder")] + list(trig.get("spells") or [])
    if any(g in ren.get("gems", {}) or catalog.is_removed_gem(g) for g in gems if g):
        out.append("uses_removed_or_renamed_gem")
    if any((u.get("name") if isinstance(u, dict) else u) in ren.get("uniques", {}) for u in sk.get("uniques") or []):
        out.append("uses_renamed_unique")
    if any(reworked_unique(u.get("name") if isinstance(u, dict) else u) for u in sk.get("uniques") or []):
        out.append("uses_reworked_unique")
    if any(asc_node_status(sk.get("ascendancy"), n) for n in sk.get("ascendancy_nodes") or []):
        out.append("uses_reworked_ascendancy_node")
    if set(sk.get("keystones") or []) & set(game().get("reworked_keystones") or []):
        out.append("uses_reworked_keystone")
    if nerfed_piece(sk):
        out.append("uses_1_0_nerfed_piece")
    return out


def nerfed_piece(skeleton: dict) -> str | None:
    """Name of the first gem, ascendancy node or unique in the skeleton that builder_rules.nerfed_1_0 lists,
    or None. Main skill, trigger spells and feeder, extra skills and supports all count."""
    if not is_1_0_rules():
        return None
    nf = rules().get("nerfed_1_0", {})
    sk = skeleton or {}
    trig = sk.get("trigger") or {}
    gems = [sk.get("main_skill"), (sk.get("tags") or {}).get("main_skill_name"), trig.get("feeder"),
            trig.get("meta"), *(trig.get("spells") or []), *(sk.get("extra_skills") or []), *(sk.get("supports") or [])]
    names = {str(g).lower(): g for g in gems if g}
    if "metacastoncritplayer" in names:          # meta gems are recorded by id
        names["cast on critical"] = "Cast on Critical"
    for g in nf.get("gems") or {}:
        if g.lower() in names or g.replace(" ", "").lower() + "player" in names:
            return g
    for n in sk.get("ascendancy_nodes") or []:
        if n in (nf.get("ascendancy_nodes") or {}).get(sk.get("ascendancy"), []):
            return n
    for u in sk.get("uniques") or []:
        u = u.get("name") if isinstance(u, dict) else u
        if u in (nf.get("uniques") or {}):
            return u
    return None


@lru_cache(maxsize=1)
def official_uniques_1_0() -> dict[str, dict]:
    """Uniques with full 1.0 text from the official Full Release page, by 1.0 name. Each record says whether it
    is new in 1.0, renamed, or a rework of a unique PoB 0.5 already has (status_1_0, renamed_from)."""
    if not os.path.exists(UNIQUES_1_0_FILE):
        return {}
    out = {}
    for ln in open(UNIQUES_1_0_FILE, encoding="utf-8"):
        if ln.strip():
            r = json.loads(ln)
            out[r["name"]] = r
    return out


def reworked_unique(name: str | None) -> dict | None:
    """The official 1.0 record for a unique as PoB 0.5 names it, when 1.0 changed its text (reworked or
    renamed). None for uniques the official data does not cover and for brand-new 1.0 uniques."""
    if not name:
        return None
    for r in official_uniques_1_0().values():
        if (r.get("in_pob_0_5") or r.get("renamed_from")) and name in (r["name"], r.get("renamed_from")):
            return r
    return None


def support_prior(skill: str | None) -> list[str]:
    """Support base names (lower case, no I/II/III) the synth beam keeps in its pool for this main skill:
    the skill's own creator links first, then the staples. Empty under 0.5 rules."""
    if not is_1_0_rules():
        return []
    sp = rules().get("support_prior", {})
    names = list((sp.get("by_skill") or {}).get(skill or "", [])) + list(sp.get("staples") or [])
    return list(dict.fromkeys(n.strip().lower() for n in names if n))


def support_prior_reserve() -> int:
    return int(rules().get("support_prior", {}).get("reserve", 0)) if is_1_0_rules() else 0


def socketed_gems(skills) -> list[str]:
    """Gem names in an engine skills view (archive slim_skills shape: {"groups": [{"gems": [{"name"}]}]})."""
    groups = (skills or {}).get("groups") if isinstance(skills, dict) else skills
    return [gm.get("name") for g in groups or [] if isinstance(g, dict) for gm in g.get("gems") or []
            if isinstance(gm, dict) and gm.get("name") and gm.get("enabled", True) is not False]


def record_flags(skeleton: dict | None, doc: dict | None, audit: dict | None, skills=None) -> list[str]:
    """Every pre-1.0 flag for one build, prefixed so the archive ranks it as unverified (tier 1).
    Empty when the data is already 1.0 or the game rules are 0.5."""
    if not data_is_pre_1_0():
        return []
    fl = skeleton_flags(skeleton or {})
    if "uses_removed_or_renamed_gem" not in fl:
        from exilegen.builder import catalog
        ren = catalog.removed().get("renamed_1_0", {}).get("gems", {})
        if any(g in ren or catalog.is_removed_gem(g) for g in socketed_gems(skills)):
            fl.append("uses_removed_or_renamed_gem")
    if audit:
        fl += flags_from_audit(audit, doc)
    ks = {k.get("name") if isinstance(k, dict) else k for k in ((doc or {}).get("keystones") or [])}
    if ks & set(game().get("reworked_keystones") or []) and "uses_reworked_keystone" not in fl:
        fl.append("uses_reworked_keystone")
    return [FLAG_PREFIX + f for f in dict.fromkeys(fl)]


def display_name(name: str | None) -> str | None:
    """Old PoB name -> 'Old (1.0: New)' for renamed gems and uniques, for reports."""
    if not name or not is_1_0_rules():
        return name
    from exilegen.builder import catalog
    ren = catalog.removed().get("renamed_1_0", {})
    new = ren.get("gems", {}).get(name) or ren.get("uniques", {}).get(name)
    return f"{name} (1.0: {new})" if new else name
