"""Popularity report for one poe.ninja snapshot, without PoB evaluation.

Usage: python3 -I daily_meta.py RUN_DIR [--prev PREV_RUN_DIR] [--baseline OLD_OVERVIEW_JSON]

Play shares come from overview.json (the whole ladder). Gem links and items come from the
sampled PoB codes in builds.jsonl, which are stratified, so those are "what the sample runs",
not play share. Writes RUN_DIR/report.md and RUN_DIR/shares.csv.
"""
import sys, os, json, csv, zlib, base64, re, argparse, collections, html

ap = argparse.ArgumentParser()
ap.add_argument("run"); ap.add_argument("--prev"); ap.add_argument("--baseline")
a = ap.parse_args()
run = a.run.rstrip("/") + "/"
ov = json.load(open(run + "overview.json"))
total = ov.get("totalCharacters") or 1


def shares(o):
    t = o.get("totalCharacters") or 1
    return {d: {n: 100.0 * c / t for n, c in v["counts"]} for d, v in o.get("dimensions", {}).items()}


cur = shares(ov)
prev = shares(json.load(open(a.prev.rstrip("/") + "/overview.json"))) if a.prev else None
base = shares(json.load(open(a.baseline))) if a.baseline else None


def fmt_d(x):
    return "" if x is None else f"{x:+.1f}"


def table(dim, n, title, note=""):
    rows = sorted(cur.get(dim, {}).items(), key=lambda kv: -kv[1])[:n]
    if not rows: return f"### {title}\n\nNo data.\n"
    hdr = "| # | " + title.split(" (")[0] + " | play % |" + (" Δ prev |" if prev else "") + (" Δ 0.5 |" if base else "")
    sep = "|---|---|---|" + ("---|" if prev else "") + ("---|" if base else "")
    out = [f"### {title}", "", note, "", hdr, sep] if note else [f"### {title}", "", hdr, sep]
    for i, (k, v) in enumerate(rows, 1):
        line = f"| {i} | {k} | {v:.1f} |"
        if prev: line += f" {fmt_d(v - prev.get(dim, {}).get(k, 0.0))} |"
        if base:
            b = base.get(dim, {}).get(k)
            line += f" {'new' if b is None else fmt_d(v - b)} |"
        out.append(line)
    return "\n".join(out) + "\n"


def movers(ref, label, dims=("class", "skills", "keypassives", "items", "spiritgems")):
    out = []
    for d in dims:
        ch = [(k, v - ref.get(d, {}).get(k, 0.0)) for k, v in cur.get(d, {}).items() if v >= 1.0 or ref.get(d, {}).get(k, 0) >= 1.0]
        ch += [(k, -v) for k, v in ref.get(d, {}).items() if k not in cur.get(d, {}) and v >= 1.0]
        ch = [kv for kv in ch if abs(kv[1]) >= 0.05]
        ch.sort(key=lambda kv: -abs(kv[1]))
        if ch:
            out.append(f"- **{d}**: " + ", ".join(f"{k} {fmt_d(x)}" for k, x in ch[:8]))
    return f"### Biggest moves vs {label} (percentage points)\n\n" + ("\n".join(out) if out else "None.") + "\n"


# ---- sampled PoB codes: main-skill links and uniques
def decode(code):
    try: return zlib.decompress(base64.urlsafe_b64decode(code + "=" * (-len(code) % 4))).decode("utf-8", "replace")
    except Exception: return ""


GEM = re.compile(r'<Gem [^>]*?nameSpec="([^"]*)"[^>]*?/?>')
SKILL = re.compile(r'<Skill [^>]*>(.*?)</Skill>', re.S)
UNIQ = re.compile(r'Rarity: UNIQUE\s*\n\s*([^\n]+)')
builds = []
if os.path.exists(run + "builds.jsonl"):
    for line in open(run + "builds.jsonl"):
        try: builds.append(json.loads(line))
        except Exception: pass
links = collections.defaultdict(collections.Counter); nskill = collections.Counter()
uniq = collections.Counter(); levels = []
for b in builds:
    x = decode(b.get("code", ""))
    if not x: continue
    levels.append(int(b.get("level") or 0))
    ms = b.get("main_skill")
    for body in SKILL.findall(x):
        gems = [html.unescape(g) for g in GEM.findall(body)]
        if ms and ms in gems:
            nskill[ms] += 1
            for g in set(gems) - {ms}: links[ms][g] += 1
            break
    for u in set(m.strip() for m in UNIQ.findall(x)): uniq[u] += 1

# ---- write
L = [f"# PoE2 ladder meta: {ov.get('league')} ({ov.get('version')})", "",
     f"poe.ninja snapshot `{ov.get('version')}`, {total:,} characters, fetched {ov.get('fetchedUtc')}. "
     f"Play % is share of all characters on the ladder (a character can count for several skills). "
     + ("Δ prev compares with the previous daily snapshot. " if prev else "")
     + ("Δ 0.5 compares with the Forbidden Rites corpus (2026-11-13); 0.5 numbers are from a different game version." if base else ""), ""]
if prev: L.append(movers(prev, "previous snapshot"))
if base: L.append(movers(base, "0.5 (Forbidden Rites)"))
L.append(table("class", 25, "Ascendancies"))
L.append(table("skills", 30, "Main skills"))
L.append(table("allskills", 25, "All gems (incl. supports)"))
L.append(table("spiritgems", 15, "Spirit gems"))
L.append(table("keypassives", 20, "Keystones"))
L.append(table("anointed", 12, "Anointments"))
L.append(table("items", 25, "Items (uniques and rare slots)"))
L.append(table("traits", 15, "Traits"))
L.append(table("weaponmode", 12, "Weapon modes"))
if builds:
    lv = sorted(levels)
    L += ["## Sampled builds", "",
          f"{len(builds)} builds sampled across strata (top overall, top 40 skills × their top ascendancies, top of each class). "
          f"Levels {lv[0]}–{lv[-1]}, median {lv[len(lv)//2]}. Counts below are within the sample, not play share.", "",
          "### Most-linked gems for each main skill (share of that skill's sampled builds)", ""]
    for s, n in nskill.most_common(25):
        if n < 3: continue
        top = ", ".join(f"{g} {100*c/n:.0f}%" for g, c in links[s].most_common(6))
        L.append(f"- **{s}** (n={n}): {top}")
    L += ["", "### Uniques in the sample (share of sampled builds)", "",
          ", ".join(f"{u} {100*c/len(builds):.0f}%" for u, c in uniq.most_common(30)), ""]
open(run + "report.md", "w").write("\n".join(L) + "\n")
with open(run + "shares.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["dimension", "name", "count", "play_pct", "delta_prev", "delta_0_5"])
    for d, v in ov.get("dimensions", {}).items():
        for n, c in v["counts"]:
            p = 100.0 * c / total
            w.writerow([d, n, c, f"{p:.3f}",
                        "" if not prev else f"{p - prev.get(d, {}).get(n, 0.0):.3f}",
                        "" if not base or n not in base.get(d, {}) else f"{p - base[d][n]:.3f}"])
print("wrote", run + "report.md")
