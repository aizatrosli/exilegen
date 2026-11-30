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
  rule    a link the graph has no word for (data/rule_links.json): a main skill that pierces with a unique that
          pays "for each time they have Pierced", a bow that multiplies its quiver, "+3 to Level of all Spell
          Skills" on a spell. The sentence is still the evidence; only the vocabulary is new.
  combo   two or three chains of one main skill stacked into one build, when their parts fit together (slots,
          weapon, one ascendancy) and each brings a part and a mechanism the others do not.

A kit is proven, not novel, so its score is its evidence (share of the skill's ladder builds) and not the
novelty-weighted score of the graph's chains. Both kinds are built like any other chain: chainbuild reads only
the chain's uniques, keystones, ascendancy notables and helper skills.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter

from . import catalog as catmod
from . import tempo as tempomod
from .mechgraph import Link, _payoff

KIT, COMBO, RULE = "kit", "combo", "rule"
RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "rule_links.json")
RULE_MAINS_PER_PAYOFF = 4   # main skills one rule line is paired with
RULES_PER_MAIN = 4

MIN_N = 5               # builds wearing the unique with the skill
MIN_LIFT = 3.0          # times more often with this skill than on the whole ladder
MIN_SHARE = 0.2         # of the skill's ladder builds
PAIR_LIFT = 1.5         # two uniques of one kit are worn together at least this much more than chance
MAX_KIT = 3             # uniques in one kit (a build skeleton holds three)
SINGLES_PER_SKILL = 2   # extra chains with one kit unique each
KEYSTONE_SHARE, KEYSTONE_LIFT = 0.5, 2.0
MAX_STACK = 3           # chains in one combo
COMBOS_PER_MAIN = 3
MAX_UNIQUES = 3         # in one combo (a build skeleton holds three)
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


def stacks(g, cat: catmod.Catalog | None, pool: list[dict], around: str | None = None, skip: set | None = None,
           per_main: int = COMBOS_PER_MAIN) -> list[dict]:
    """Combos: for each main skill, its best chains stacked while every added chain brings a new part and a new
    mechanism and the whole still fits one character. With `around`, every combo starts from a chain of that
    kind (whatever its score) and the chains of that kind are otherwise left out: a second pass that leaves the
    first pass's combos, and their ids, as they were."""
    cat = cat or g.cat
    by_main: dict[str, list[dict]] = {}
    for c in pool:
        if c.get("reaction") or c["kind"] == COMBO or (c.get("score", 0) < MIN_PART_SCORE and c["kind"] != around):
            continue
        if any(k not in g.entities for k in c["path"]):
            continue
        by_main.setdefault(c["main_skill"], []).append(c)
    out, seen = [], set()
    for mid in sorted(by_main):
        main = cat.skills[mid]
        cs = sorted(by_main[mid], key=lambda c: (-c["score"], c["id"]))
        bases = [c for c in cs if c["kind"] == around] if around else cs
        made = 0
        for base in bases[:BASES_PER_MAIN]:
            if made >= per_main:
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
            d = _stack(g, main, parts)
            if skip and d["id"] in skip:
                continue
            out.append(d)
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


# ------------------------------------------------------------------------------------------------ rule links
def load_rules(path: str = RULES_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def skill_fits(s: dict, want: dict | None, tempo: dict | None = None) -> bool:
    if not want:
        return True
    types = set(s.get("types") or [])
    if not set(want.get("types_all") or []) <= types or set(want.get("types_none") or []) & types:
        return False
    if want.get("types_any") and not set(want["types_any"]) & types:
        return False
    if want.get("text"):
        rx = re.compile(want["text"], re.I)
        if not rx.search(s.get("description") or "") and not any(rx.search(x) for x in s.get("stat_ids") or []):
            return False
    if want.get("cooldown_min") is not None:
        if ((tempo or {}).get(s["id"]) or {}).get("cooldown", 0.0) < want["cooldown_min"]:
            return False
    return True


def _payers(g, rx: re.Pattern):
    """(entity, line) of every unique, keystone or notable with a line the pattern reads."""
    for e in sorted(g.entities.values(), key=lambda e: e.key):
        if e.kind not in ("unique", "keystone", "asc"):
            continue
        src = (g.cat.uniques.get(e.name) or {}).get("lines") if e.kind == "unique" else e.meta.get("lines")
        lines = [l for l in src or [] if rx.search(l)]
        if lines:           # the line that pays most, and of two alike the one not tied to attacks
            yield e, max(lines, key=lambda l: (_payoff(l), "Attack" not in l))


LEVEL_WORDS = {"Elemental": ("Fire", "Cold", "Lightning")}


def _level_fits(s: dict, words: list[str]) -> bool:
    types = set(s.get("types") or []) | set(s.get("damage_types") or [])
    return all((set(LEVEL_WORDS[w]) & types) if w in LEVEL_WORDS else (w in types) for w in words)


def rules(g, cat: catmod.Catalog | None = None, data: dict | None = None) -> list[dict]:
    cat, data = cat or g.cat, data or load_rules()
    tempo = tempomod.load()
    tempo = tempo.get("skills", tempo) if isinstance(tempo, dict) else {}
    mains = sorted(((e, cat.skills[e.meta["skill"]]) for e in g.entities.values()
                    if e.kind == "skill" and e.meta.get("skill") in cat.skills), key=lambda x: x[0].key)
    dmg = [(e, s) for e, s in mains if ("Damage" in (s.get("types") or []) or s.get("damage_types"))
           and not {"Persistent", "HasReservation", "Herald"} & set(s.get("types") or [])]
    raw = []            # (fit, main, path, token, links, info)

    def add(spec, pay, line, path, me, s, tok, info, made_line):
        if not g._legal(path, s):
            return
        c = g.compat(Link(tok, 1.0, line, payoff=pay), s)
        if c <= 0.2:
            return
        fit = spec * pay * c
        raw.append((fit, s, path + [me], tok, [Link(tok, 1.0, made_line), Link(tok, 1.0, line, payoff=pay)], info))

    for r in data.get("skill") or []:
        rx = re.compile(r["consumer"], re.I)
        fits = [(e, s) for e, s in dmg if skill_fits(s, r.get("skill"), tempo)]
        for b, line in _payers(g, rx):
            pay = r.get("payoff") or _payoff(line) or 0.6
            for me, s in fits:
                add(r["spec"], pay, line, [b], me, s, r["token"], {"rule": r["token"], "say": r["say"]},
                    f"{s['name']} {r['say']}")
    gl = data.get("gem_level")
    if gl:
        rx = re.compile(gl["consumer"])
        for b, line in _payers(g, rx):
            m = rx.search(line)
            levels = (int(m.group(1)) + int(m.group(2) or m.group(1))) / 2.0
            words = m.group(3).split()
            if levels < gl.get("min_levels", 2):
                continue
            for me, s in dmg:
                if not s.get("is_gem") or not _level_fits(s, words):
                    continue
                pay = min(1.0, (0.2 if "Spell" in s["types"] or "Minion" in s["types"] else 0.1) * levels)
                tok = gl["token"] + ":" + " ".join(words)
                kind = " ".join(words)
                add(gl["spec"], pay, line, [b], me, s, tok, {"rule": "level", "say": f"is one of the {kind} skills"},
                    f"{s['name']} is one of the {kind} skills and its damage grows with gem level")
    for r in data.get("pair") or []:
        rx = re.compile(r["consumer"], re.I)
        want = r["producer"]
        prx = re.compile(want["line"], re.I) if want.get("line") else None
        makers = []
        for e in sorted(g.entities.values(), key=lambda e: e.key):
            u = cat.uniques.get(e.name) if e.kind == "unique" else None
            if not u:
                continue
            if want.get("base_type") and u.get("base_type") == want["base_type"]:
                makers.append((e, f"{e.name} is a {want['base_type']}"))
            elif prx:
                line = next((l for l in u.get("lines") or [] if prx.search(l)), None)
                if line:
                    makers.append((e, line))
        fits = [(e, s) for e, s in dmg if skill_fits(s, r.get("skill"), tempo)]
        # an item class is only worth multiplying for a skill the item already does something for: one that a
        # rule above pairs with it, or one that uses its weapon
        uses = {(x[2][0].key, x[1]["id"]) for x in raw if len(x[2]) == 2}
        for b, line in _payers(g, rx):
            pay = r.get("payoff") or _payoff(line) or 0.6
            for a, made in makers:
                if a is b:
                    continue
                for me, s in fits:
                    if want.get("base_type") and (a.key, s["id"]) not in uses \
                            and not (r.get("or_skill") and skill_fits(s, r["or_skill"], tempo)):
                        continue
                    add(r["spec"], pay, line, [a, b], me, s, r["token"], {"rule": r["token"], "say": r["say"]}, made)
    raw.sort(key=lambda x: (-x[0], x[1]["id"], [p.key for p in x[2]]))
    out = []
    for fit, s, path, tok, links, info in raw:
        d = g._chain(RULE, path, [tok], s, fit, links, {"rule": info})
        names = [p.name for p in path[:-1]]
        if len(names) == 1:
            d["thesis"] = f"{links[0].line}, and {names[0]} pays for exactly that ('{links[1].line[:80]}')"
        else:
            d["thesis"] = (f"{names[0]} gives {info['say']} ('{links[0].line[:60]}'), which {names[1]} pays off on "
                           f"('{links[1].line[:70]}') for {s['name']}")
        out.append(d)
    out.sort(key=lambda d: (-d["score"], d["id"]))
    by_pay, by_main, kept = Counter(), Counter(), []
    seen_pair = (_stats(cat)[1].get("unique_skill") or {})
    for d in out:           # a pairing the ladder already plays is kept whatever the caps say
        d["rule"] = dict(d["rule"], ladder=min((seen_pair.get(f"{u}||{d['main_name']}", 0) for u in d["uniques"]), default=0))
    out.sort(key=lambda d: (d["rule"]["ladder"] < MIN_N, -d["score"], d["id"]))
    for d in out:
        pay = tuple(k for k in d["path"] if not k.startswith("skill:"))
        if d["rule"]["ladder"] < MIN_N and (by_pay[pay] >= RULE_MAINS_PER_PAYOFF or by_main[d["main_skill"]] >= RULES_PER_MAIN):
            continue
        by_pay[pay] += 1
        by_main[d["main_skill"]] += 1
        kept.append(d)
    kept.sort(key=lambda d: (-d["score"], d["id"]))
    # the links are entered on the entities last, for the chains that were kept: the graph view draws them
    for d in kept:
        tok = d["tokens"][0]
        ents = [g.entities[k] for k in d["path"]]
        ev = d["evidence"]
        if len(ents) == 2:
            ents[1].add("p", Link(tok, 1.0, ev[0]))
            ents[0].add("c", Link(tok, 1.0, ev[1], payoff=1.0))
        else:
            ents[0].add("p", Link(tok, 1.0, ev[0]))
            ents[1].add("c", Link(tok, 1.0, ev[1], payoff=1.0))
    return kept


def _worn(sk) -> set:
    return {u["name"] if isinstance(u, dict) else u for u in (getattr(sk, "uniques", None) or [])}


def buildable(chains: list[dict], cat: catmod.Catalog, seed: int = 7) -> tuple[list[dict], Counter]:
    """The chains a build skeleton can be made of, and why the others were dropped. The graph's own legality
    check knows slots and one ascendancy; the skeleton also knows which weapon the skill ends up with (a quiver
    needs a bow in hand, a Concoction cannot be thrown with a wand)."""
    import random
    from .skeletons import Generator
    gen = Generator(cat, chains=[])
    kept, why = [], Counter()
    for c in chains:
        sk = gen._src_mechanics_graph(random.Random(f"{seed}:{c['id']}"), [], chain=c)
        if sk is None:
            why[(gen.last_reject or "rejected").split(":")[0]] += 1
        elif set(c["uniques"]) - _worn(sk):
            # the skeleton holds three uniques and puts the one that grants the skill first: a chain that then
            # loses one of its own would be built, and scored, as a different chain
            why["a chain unique does not fit beside the one that grants the skill"] += 1
        else:
            kept.append(c)
    return kept, why
