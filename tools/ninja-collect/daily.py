"""Daily poe.ninja ladder pull for the current PoE2 league, then the popularity report.

Usage: python3 tools/ninja-collect/daily.py ROOT [--league URL] [--max-minutes N] [--full]

ROOT holds one folder per snapshot (runs/<version>/) plus state.json and latest.json.
Each run folder gets overview.json, builds.jsonl, progress.json and report.md.
The pull is resumable: rerun with the same ROOT until it exits 0.

Exit codes: 0 report written, 2 no public 1.0 ladder snapshot yet, 3 snapshot unchanged since
the last report, 4 collection not finished (rerun to resume), 5 poe.ninja blocked or failed.
"""
import sys, os, json, time, subprocess, argparse, datetime, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ninja

# Daily sample: smaller than the 0.5 corpus (about 600 builds, ~12 min at 1 req/s). --full uses collect.py defaults.
DAILY = {"NINJA_N_SKILLS": "40", "NINJA_ASC_PER_SKILL": "3", "NINJA_PER_COMBO": "4", "NINJA_TOP_OVERALL": "100", "NINJA_PER_CLASS_TOP": "3"}
SKIP_WORDS = ("hardcore", "hc ", "ssf", "ruthless", "exilecon", "(pl")
OLD = ("forbidden rites", "runes of aldur", "early access")


def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def get_json(path):
    st, b = ninja.get(path)
    if st != 200: raise RuntimeError(f"{path} -> {st}")
    return json.loads(b)


def discover(league=None):
    """Return (snapshot dict or None, diagnostics). Snapshot: {league, url, version, overview}."""
    # Since 1.0, snapshot-versions answers only per league (?league=<url>); the league list is in index-state.
    leagues = get_json("/poe2/api/data/build-index-state").get("leagueBuilds", [])
    pub = [l["url"] for l in get_json("/poe2/api/data/index-state").get("buildLeagues", []) if not l.get("isPrivate")]
    snaps = []
    for url in pub:
        low = url.lower()
        if not league and (any(w.strip() in low for w in ("hc", "ssf", "ruthless", "exilecon")) or any(o.replace(" ", "") in low for o in OLD)):
            continue
        for s in get_json(f"/poe2/api/data/snapshot-versions?league={url}") or []:
            snaps.append(s)
    totals = {l.get("leagueUrl"): l.get("total") for l in leagues}
    names = {l.get("leagueUrl"): l.get("leagueName") for l in leagues}
    diag = {"checkedUtc": now(), "snapshotVersions": len(snaps) if isinstance(snaps, list) else snaps,
            "publicLeagues": [(l.get("leagueName"), l.get("total")) for l in leagues if l.get("category") in (0, 1)]}
    cands = []
    for s in snaps if isinstance(snaps, list) else []:
        url = s.get("url") or s.get("leagueUrl") or ""
        name = s.get("name") or s.get("leagueName") or names.get(url) or url
        typ = s.get("type", "exp")
        ver = s.get("version")
        ovw = s.get("snapshotName") or s.get("overview") or url
        if not ver or typ not in ("exp", None): continue
        low = f"{name} {url}".lower()
        if league:
            if league not in (url, name, ovw): continue
        elif any(w in low for w in SKIP_WORDS) or any(o in low for o in OLD) or s.get("isPrivate"):
            continue
        cands.append({"league": name, "url": url, "version": ver, "overview": ovw, "total": totals.get(url)})
    # 1.0 may launch without a challenge league, so Standard counts, but a challenge league wins over it.
    if not league and any("standard" not in (c["url"] + c["league"]).lower() for c in cands):
        cands = [c for c in cands if "standard" not in (c["url"] + c["league"]).lower()]
    diag["candidates"] = cands
    cands.sort(key=lambda c: -(c["total"] or 0))
    return (cands[0] if cands else None), diag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--league", help="league url, name or overview to force (e.g. standard)")
    ap.add_argument("--max-minutes", type=float, default=8.0, help="stop collecting after this long; rerun resumes")
    ap.add_argument("--full", action="store_true", help="use the full 0.5-corpus sample sizes")
    ap.add_argument("--baseline", default="", help="older overview.json to compare against (e.g. the 0.5 corpus)")
    ap.add_argument("--force", action="store_true", help="re-report even if the snapshot is unchanged")
    a = ap.parse_args()
    root = a.root.rstrip("/") + "/"
    os.makedirs(root + "runs", exist_ok=True)
    statep = root + "state.json"
    state = json.load(open(statep)) if os.path.exists(statep) else {}
    try:
        snap, diag = discover(a.league)
    except Exception as e:
        print("discovery failed:", e); return 5
    state["lastCheck"] = diag
    def save():
        json.dump(state, open(statep, "w"), indent=1)
    if not snap:
        save(); print("no public 1.0 ladder snapshot yet:", json.dumps(diag)); return 2
    run = root + "runs/" + snap["version"] + "/"
    if state.get("lastReported") == snap["version"] and not a.force and os.path.exists(run + "report.md"):
        save(); print("unchanged snapshot", snap["version"]); return 3
    os.makedirs(run, exist_ok=True)
    json.dump(snap, open(run + "snapshot.json", "w"), indent=1)
    env = dict(os.environ, NINJA_VERSION=snap["version"], NINJA_OVERVIEW=snap["overview"], NINJA_LEAGUE=snap["league"],
               EXILEGEN_CORPUS=run, EXILEGEN_CACHE=root + ".cache/" + snap["version"] + "/")
    if not a.full: env.update(DAILY)
    prog = {}
    try:
        r = subprocess.run([sys.executable, "-I", HERE + "/collect.py"], env=env, timeout=a.max_minutes * 60, check=False)
        if r.returncode != 0:
            save(); print("collect.py failed with exit", r.returncode); return 5
    except subprocess.TimeoutExpired:
        pass
    if os.path.exists(run + "progress.json"): prog = json.load(open(run + "progress.json"))
    st = prog.get("state")
    if st in ("stopped-blocked", "stopped-failures"):
        save(); print("collection stopped:", prog); return 5
    if st != "done":
        save(); print("collection in progress:", prog); return 4
    # Report: compare with the previous reported run and the baseline.
    prev = state.get("lastReported")
    cmd = [sys.executable, "-I", os.path.join(HERE, "..", "analysis", "meta", "daily_meta.py"), run]
    if prev and prev != snap["version"] and os.path.exists(root + "runs/" + prev + "/overview.json"):
        cmd += ["--prev", root + "runs/" + prev]
    if a.baseline: cmd += ["--baseline", a.baseline]
    r = subprocess.run(cmd)
    if r.returncode != 0: save(); return 5
    state["lastReported"] = snap["version"]; state["lastReportedUtc"] = now()
    save()
    json.dump({"version": snap["version"], "league": snap["league"], "run": run, "report": run + "report.md", "updatedUtc": now()},
              open(root + "latest.json", "w"), indent=1)
    print("report:", run + "report.md"); return 0


if __name__ == "__main__":
    sys.exit(main())
