"""Chains the state graph cannot find: ladder kits and stacked combos.

The mechanics graph (mechgraph.py) links two parts only through a named state: one makes Shock, the other pays
off on it. Most build-defining uniques work by a rule or by scaling instead ("Each Arrow fired is a Crescendo
... Arrow", "increased bonuses gained from Equipped Quiver", "Wind Skills ... count as being boosted by Ignited,
Shocked, and Chilled Ground"), so they never get a link, and a chain never holds more than two uniques. On the
1,488-build ladder sample a build wears six uniques, and none of the 33 clearly deliberate unique and skill
pairings was in the pool. Two additions, both made after the graph's own chains and from data already loaded:

  kit     a main skill with the uniques (and keystones) the ladder wears with it far more often than with other
          skills: evidence is co-occurrence, not a parsed sentence. One chain holds the whole kit when its
          uniques are also worn together and fit one set of slots; each strong unique also gets a chain of its
          own, so a build can show what the single item adds.
  combo   two or three chains of one main skill stacked into one build, when their parts fit together (slots,
          weapon, one ascendancy) and each brings a part and a mechanism the others do not.

A kit is proven, not novel, so its score is its evidence (share of the skill's ladder builds) and not the
novelty-weighted score of the graph's chains. Both kinds are built like any other chain: chainbuild reads only
the chain's uniques, keystones, ascendancy notables and helper skills.
"""
from __future__ import annotations

import math
from collections import Counter

from . import catalog as catmod
from .mechgraph import Link

KIT, COMBO = "kit", "combo"

MIN_N = 5               # builds wearing the unique with the skill
MIN_LIFT = 3.0          # times more often with this skill than on the whole ladder
MIN_SHARE = 0.2         # of the skill's ladder builds
PAIR_LIFT = 1.5         # two uniques of one kit are worn together at least this much more than chance
MAX_KIT = 4             # uniques in one kit
SINGLES_PER_SKILL = 2   # extra chains with one kit unique each
KEYSTONE_SHARE, KEYSTONE_LIFT = 0.5, 2.0
MAX_STACK = 3           # chains in one combo
COMBOS_PER_MAIN = 3
MAX_UNIQUES = 4         # in one combo
BASES_PER_MAIN = 4      # best chains of a skill a combo may start from
MIN_PART_SCORE = 0.2


def token(skill_name: str) -> str:
    return "ladder:" + skill_name


def _stats(cat: catmod.Catalog) -> tuple[dict, dict, int]:
    corpus = cat.corpus or {}
    return corpus.get("single") or {}, corpus.get("pair") or {}, int(corpus.get("sample_n") or 0)


def specific(cat: catmod.Catalog, kind: str = "unique") -> dict[str, list[dict]]:
    """skill name -> the uniques (or keystones) the ladder wears with it, strongest first:
    [{"name", "n", "share", "lift"}]. share = of the skill's builds, lift = against the whole ladder."""
    single, pair, total = _stats(cat)
    counts, skills = single.get(kind) or {}, single.get("skill") or {}
    out: dict[str, list[dict]] = {}
    for key, n in (pair.get(kind + "_skill") or {}).items():
        name, _, skill = key.partition("||")
        n_part, n_skill = counts.get(name, 0), skills.get(skill, 0)
        if n < MIN_N or not n_part or not n_skill or not total:
            continue
        share, lift = n / n_skill, (n / n_part) / (n_skill / total)
        out.setdefault(skill, []).append({"name": name, "n": n, "share": round(share, 3), "lift": round(lift, 2),
                                          "skill_n": n_skill})
    for rows in out.values():
        rows.sort(key=lambda r: (-r["n"], r["name"]))
    return out


def _worn_together(cat: catmod.Catalog, a: str, b: str) -> float:
    single, pair, total = _stats(cat)
    counts = single.get("unique") or {}
    x, y = sorted((a, b))
    n = (pair.get("unique_unique") or {}).get(f"{x}||{y}", 0)
    if not n or not counts.get(a) or not counts.get(b) or not total:
        return 0.0
    return n * total / (counts[a] * counts[b])


def _fit(rows: list[dict]) -> float:
    """Evidence of a kit: how much of the skill's ladder wears its parts (the weakest part counts double)."""
    shares = [r["share"] for r in rows]
    return round(min(0.9, 0.25 + 0.5 * (sum(shares) + min(shares)) / (len(shares) + 1)), 4)


def kits(g, cat: catmod.Catalog | None = None) -> tuple[list[dict], dict]:
    """-> (kit chains, info). info["missing"] lists the ladder's skill-specific uniques the item list lacks."""
    cat = cat or g.cat
    uniq, keys = specific(cat, "unique"), specific(cat, "keystone")
    mains = {cat.skills[e.meta["skill"]]["name"]: (e, cat.skills[e.meta["skill"]])
             for e in g.entities.values() if e.kind == "skill" and e.meta.get("skill") in cat.skills}
    out, missing, seen = [], Counter(), set()
    for skill in sorted(uniq):
        if skill not in mains:
            continue
        me, main = mains[skill]
        strong = [r for r in uniq[skill] if r["lift"] >= MIN_LIFT and r["share"] >= MIN_SHARE]
        for r in strong:
            if "unique:" + r["name"] not in g.entities:
                missing[r["name"]] += r["n"]
        strong = [r for r in strong if "unique:" + r["name"] in g.entities
                  and g._legal([g.entities["unique:" + r["name"]]], main)]
        if not strong:
            continue
        kit = [strong[0]]
        for r in strong[1:]:
            if len(kit) >= MAX_KIT:
                break
            ents = [g.entities["unique:" + x["name"]] for x in kit + [r]]
            if g._legal(ents, main) and all(_worn_together(cat, r["name"], x["name"]) >= PAIR_LIFT for x in kit):
                kit.append(r)
        kst = [r for r in keys.get(skill, []) if r["share"] >= KEYSTONE_SHARE and r["lift"] >= KEYSTONE_LIFT
               and "keystone:" + r["name"] in g.entities][:2]
        sets = [kit] + [[r] for r in strong if len(kit) > 1 or r is not kit[0]][:SINGLES_PER_SKILL]
        for i, rows in enumerate(sets):
            names = tuple(sorted(r["name"] for r in rows))
            if (skill, names) in seen:
                continue
            seen.add((skill, names))
            ks = kst if i == 0 else []
            path = [g.entities["unique:" + r["name"]] for r in rows] + [g.entities["keystone:" + r["name"]] for r in ks] + [me]
            if not g._legal(path, main):
                path, ks = [p for p in path if p.kind != "keystone"], []
            tok = token(skill)
            links = []
            for r, p in zip(rows + ks, path):
                line = (f"{r['n']} of {r['skill_n']} ladder {skill} builds use {r['name']}, "
                        f"{r['lift']:g} times its usual rate")
                p.add("p", Link(tok, min(1.0, r["share"]), line))
                links.append(Link(tok, min(1.0, r["share"]), line))
            me.add("c", Link(tok, 1.0, f"{skill}: what the ladder builds around it", payoff=1.0))
            d = g._chain(KIT, path, [tok], main, _fit(rows), links,
                         {"kit": {"skill_n": rows[0]["skill_n"], "uniques": rows, "keystones": ks}})
            d["score"] = d["fit"]
            d["thesis"] = thesis(d)
            d["evidence"] = [l.line for l in links] + [ln for r in rows for ln in _lines(cat, r["name"])]
            out.append(d)
    out.sort(key=lambda d: (-d["score"], d["id"]))
    return out, {"kits": len(out), "missing": [{"name": n, "n": k} for n, k in missing.most_common()]}


def _lines(cat: catmod.Catalog, unique: str, limit: int = 2) -> list[str]:
    """The unique's own lines that read like a rule rather than a plain stat."""
    lines = (cat.uniques.get(unique) or {}).get("lines") or []
    rules = [l for l in lines if not l[:1] in "+-(0123456789" and "Selected Alt Variant" not in l]
    return [f"{unique}: {l}" for l in (rules or lines)[:limit]]


def thesis(d: dict) -> str:
    k = d["kit"]
    parts = [f"{r['name']} ({r['n']} of {r['skill_n']})" for r in k["uniques"] + k["keystones"]]
    return f"Ladder {d['main_name']} builds are built around {_join(parts)}"


def _join(xs: list[str]) -> str:
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def stacks(g, cat: catmod.Catalog | None, pool: list[dict]) -> list[dict]:
    """Combos: for each main skill, its best chains stacked while every added chain brings a new part and a new
    mechanism and the whole still fits one character."""
    cat = cat or g.cat
    by_main: dict[str, list[dict]] = {}
    for c in pool:
        if c.get("reaction") or c["kind"] == COMBO or c.get("score", 0) < MIN_PART_SCORE:
            continue
        if any(k not in g.entities for k in c["path"]):
            continue
        by_main.setdefault(c["main_skill"], []).append(c)
    out, seen = [], set()
    for mid in sorted(by_main):
        main = cat.skills[mid]
        cs = sorted(by_main[mid], key=lambda c: (-c["score"], c["id"]))
        made = 0
        for base in cs[:BASES_PER_MAIN]:
            if made >= COMBOS_PER_MAIN:
                break
            parts = [base]
            for c in cs:
                if len(parts) >= MAX_STACK:
                    break
                if c is base or not _adds(g, main, parts, c):
                    continue
                parts.append(c)
            if len(parts) < 2:
                continue
            key = tuple(sorted(p["id"] for p in parts))
            if key in seen:
                continue
            seen.add(key)
            out.append(_stack(g, main, parts))
            made += 1
    out.sort(key=lambda d: (-d["score"], d["id"]))
    return out


def _gear(c: dict) -> set[str]:
    """What a chain adds to the character besides its skills."""
    return {k for k in c["path"] if not k.startswith(("skill:", "util:"))}


def _adds(g, main: dict, parts: list[dict], c: dict) -> bool:
    have_gear = set().union(*(_gear(p) for p in parts))
    have_tok = set().union(*(set(p["tokens"]) for p in parts))
    if not _gear(c) - have_gear or not set(c["tokens"]) - have_tok:
        return False
    keys = list(dict.fromkeys(k for p in parts + [c] for k in p["path"]))
    ents = [g.entities[k] for k in keys]
    if sum(1 for e in ents if e.kind == "unique") > MAX_UNIQUES:
        return False
    return g._legal(ents, main)


def _stack(g, main: dict, parts: list[dict]) -> dict:
    keys = list(dict.fromkeys(k for p in parts for k in p["path"]))
    tokens = list(dict.fromkeys(t for p in parts for t in p["tokens"]))
    miss = 1.0
    for p in parts:
        miss *= 1.0 - min(0.95, p["fit"])
    links = [Link(p["tokens"][0], p["fit"], p["thesis"]) for p in parts]
    d = g._chain(COMBO, [g.entities[k] for k in keys], tokens, main, 1.0 - miss, links,
                 {"combo": {"chains": [{"id": p["id"], "kind": p["kind"], "thesis": p["thesis"]} for p in parts]}})
    # the score of the best part, raised by what the others add: a stack is not more novel than its parts
    best = max(p["score"] for p in parts)
    rest = sorted((p["score"] for p in parts), reverse=True)[1:]
    d["score"] = round(min(0.99, best + sum(0.5 * s * (1.0 - best) for s in rest)), 4)
    d["thesis"] = f"{main['name']} with {len(parts)} mechanisms at once: " + "; ".join(p["thesis"] for p in parts)
    d["evidence"] = list(dict.fromkeys(e for p in parts for e in p.get("evidence") or []))
    return d


def say(tok: str) -> str:
    return "what the ladder pairs with " + tok.split(":", 1)[1]
