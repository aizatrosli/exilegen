"""Move the builder onto a new passive tree (the PoE2 1.0 tree) in one command, or dry-run the move.

    # the real swap, once PoB (or a game-file export) has the 1.0 tree
    python3 scripts/swap_tree.py --pob-src ../PathOfBuilding-PoE2 --pob-redux ../pob-redux --version 1_0

    # stage a tree exported from the game files before PoB ships it (a folder with tree.lua + tree.json)
    python3 scripts/swap_tree.py ... --version 1_0 --tree-from /path/to/export/1_0

    # rehearsal: stage a copy of the 0.5 tree as "1_0", everything goes to a scratch folder, no repo changes
    python3 scripts/swap_tree.py ... --version 1_0 --tree-from <PoB-PoE2>/src/TreeData/0_5 --dry-run

Steps (each one stops the script on failure):
  1. stage    (only with --tree-from) copy the tree into <PoB-PoE2>/src/TreeData/<v> and <pob-redux>/trees/poe2/<v>,
              and list <v> in PoB's GameVersions.lua. The PoB checkout then differs from the pin, so sync runs
              with --allow-commit-mismatch.
  2. sync     pob-redux's pob-sync copies PoB into the engine's data folder (--dest, or the scratch folder) and
              decodes the new tree's art (--tree-assets, which rewrites <pob-redux>/trees/poe2/art.json).
  3. engine   boot the engine on that folder; a new build must open on tree <v>.
  4. catalog  rebuild the builder caches (skills, uniques, tree, parsed mods) from it; tree.json records <v>.
  5. conds    regenerate scoring/conditions_auto.yaml against <v>.
  6. graph    re-export the mechanics graph (builder/data/chains.json).
  7. check    the builder must report the new tree and, for 1_0, stop flagging builds as pre-1.0.
  8. smoke    (--smoke N) a short builder run on the new data; the report lands in the run folder.

--dry-run copies builder/data to a scratch folder and points EXG_BUILDER_DATA at it, writes conditions and the
sync output there too, and undoes the staging in the PoB checkout and pob-redux at the end (including art.json).
Nothing tracked in either repo changes; decoded art stays in <pob-redux>/target/tree-art.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def log(msg: str) -> None:
    print(f"[swap {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(cmd: list[str], cwd: str | None = None, env: dict | None = None) -> str:
    log("$ " + " ".join(cmd))
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)
    if p.returncode != 0:
        sys.stderr.write(p.stdout[-4000:] + p.stderr[-4000:])
        raise SystemExit(f"step failed ({p.returncode}): {' '.join(cmd)}")
    return p.stdout + p.stderr


def version_num(v: str) -> str:
    a, b = v.split("_", 1)
    return f"{int(a)}.{int(b)}"


def list_in_game_versions(path: str, v: str) -> bool:
    """Add <v> to treeVersionList and treeVersions in PoB's GameVersions.lua. False when already listed."""
    text = open(path, encoding="utf-8").read()
    m = re.search(r"treeVersionList = \{([^}]*)\}", text)
    if not m:
        raise SystemExit(f"no treeVersionList in {path}")
    if f'"{v}"' in m.group(1):
        return False
    text = text.replace(m.group(0), m.group(0)[:-1].rstrip() + f', "{v}" }}')
    entry = f'\t["{v}"] = {{\n\t\tdisplay = "{v}",\n\t\tnum = {version_num(v)},\n\t}},\n'
    text = re.sub(r"(treeVersions = \{\n(?:.*\n)*?)(\})", lambda mm: mm.group(1) + entry + mm.group(2), text, count=1)
    open(path, "w", encoding="utf-8").write(text)
    return True


class Staging:
    """Copies a tree into both repos; undo() puts them back (used by --dry-run)."""

    def __init__(self, pob_src: str, redux: str, v: str):
        self.gv = os.path.join(pob_src, "src", "GameVersions.lua")
        self.dirs = [os.path.join(pob_src, "src", "TreeData", v), os.path.join(redux, "trees", "poe2", v)]
        self.gv_backup = open(self.gv, encoding="utf-8").read()
        # pob-sync --tree-assets rewrites the tree-art record for the newest tree
        self.art = os.path.join(redux, "trees", "poe2", "art.json")
        self.art_backup = open(self.art, encoding="utf-8").read() if os.path.exists(self.art) else None
        self.created: list[str] = []
        self.v = v

    def stage(self, tree_from: str) -> None:
        for d in self.dirs:
            if os.path.exists(d):
                log(f"stage: {d} already exists, kept")
                continue
            os.makedirs(d)
            self.created.append(d)
            for name in os.listdir(tree_from):
                src = os.path.join(tree_from, name)
                # pob-redux keeps only the Lua, tree.json and keywords; PoB also gets the sprite sheets
                if os.path.isfile(src) and (d.endswith(os.path.join("TreeData", self.v)) or
                                            name in ("tree.lua", "tree.json", "keywords.json")):
                    shutil.copy2(src, d)
            log(f"stage: {tree_from} -> {d}")
        if list_in_game_versions(self.gv, self.v):
            log(f"stage: listed {self.v} in GameVersions.lua")

    def undo(self) -> None:
        for d in self.created:
            shutil.rmtree(d, ignore_errors=True)
        open(self.gv, "w", encoding="utf-8").write(self.gv_backup)
        if self.art_backup is not None:
            open(self.art, "w", encoding="utf-8").write(self.art_backup)
        log("staging undone")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pob-src", required=True, help="PathOfBuilding-PoE2 checkout")
    ap.add_argument("--pob-redux", required=True, help="pob-redux checkout")
    ap.add_argument("--version", default="1_0", help="tree version to move to (default 1_0)")
    ap.add_argument("--tree-from", help="folder with the new tree.lua / tree.json to stage first")
    ap.add_argument("--dest", help="engine data folder (default <pob-redux>/src-tauri/resources/pob)")
    ap.add_argument("--corpus", default="/mnt/project-files/corpus/poe2/")
    ap.add_argument("--smoke", type=int, default=0, help="builder jobs to run on the new data (0 = skip)")
    ap.add_argument("--dry-run", action="store_true", help="scratch folder only; undo staging at the end")
    ap.add_argument("--no-tree-art", action="store_true",
                    help="sync without --tree-assets and with art.json set aside: the engine and builder work, "
                         "the app has no tree art (PoB 0.25 ships webp sheets pob-redux cannot decode yet)")
    ap.add_argument("--skip-sync", action="store_true", help="--dest already holds the synced PoB")
    ap.add_argument("--allow-mismatch", action="store_true", help="PoB checkout differs from pob-sync.toml's pin")
    ap.add_argument("--skip-patch", action="append", default=[],
                    help="pob-redux patch file name to leave out of the sync (already upstream); repeatable")
    a = ap.parse_args(argv)
    v = a.version
    pob_src, redux = os.path.abspath(a.pob_src), os.path.abspath(a.pob_redux)

    scratch = tempfile.mkdtemp(prefix=f"swap-{v}-") if a.dry_run else None
    dest = a.dest or (os.path.join(scratch, "pob") if scratch else os.path.join(redux, "src-tauri", "resources", "pob"))
    env = dict(os.environ, EXG_POB_ROOT=dest, EXG_GAME_RULES=os.environ.get("EXG_GAME_RULES", "1.0"))
    data_out = os.path.join(REPO, "exilegen", "builder", "data")
    conds_out = os.path.join(REPO, "exilegen", "scoring", "conditions_auto.yaml")
    if scratch:
        data_out = os.path.join(scratch, "builder-data")
        shutil.copytree(os.path.join(REPO, "exilegen", "builder", "data"), data_out)
        conds_out = os.path.join(scratch, "conditions_auto.yaml")
        env["EXG_BUILDER_DATA"] = data_out
        log(f"dry run in {scratch}")

    staging = Staging(pob_src, redux, v) if a.tree_from else None
    summary: dict = {"version": v, "dry_run": a.dry_run, "dest": dest, "builder_data": data_out}
    try:
        # 1. stage
        if staging:
            staging.stage(os.path.abspath(a.tree_from))
        # 2. sync
        # --tree-assets: a new newest tree needs its art decoded and recorded (trees/poe2/art.json)
        sync = ["cargo", "run", "-q", "-p", "pob-sync", "--", "--source", pob_src, "--dest", dest]
        if not a.no_tree_art:
            sync.append("--tree-assets")
        if staging or a.allow_mismatch:
            sync.append("--allow-commit-mismatch")
        art = os.path.join(redux, "trees", "poe2", "art.json")
        aside = []
        if a.no_tree_art and os.path.exists(art):
            aside.append((art, art + ".swap-aside"))
        for name in a.skip_patch:
            pp = os.path.join(redux, "patches", "poe2", name)
            if not os.path.exists(pp):
                raise SystemExit(f"no patch {pp}")
            aside.append((pp, pp + ".swap-aside"))
        if not a.skip_sync:
            for src, tmp in aside:
                os.replace(src, tmp)
            try:
                out = run(sync, cwd=redux)
            finally:
                for src, tmp in aside:
                    os.replace(tmp, src)
            summary["sync"] = [ln for ln in out.splitlines() if ln.startswith(("synced", "  "))][:3]
        if not os.path.isfile(os.path.join(dest, "TreeData", v, "tree.lua")):
            raise SystemExit(f"sync did not produce TreeData/{v}: PoB has no {v} tree yet (stage one with --tree-from)")
        # 3. engine
        probe = ("from exilegen.engine import Engine\n"
                 "e = Engine()\n"
                 "e.raw('new_build', {'name': 'swap probe'})\n"
                 "import json; print(json.dumps({'tree': e.tree(frontier=False).get('treeVersion'),"
                 " 'latest': e.lua('return latestTreeVersion')}))\n"
                 "e.close()\n")
        res = json.loads(run([sys.executable, "-c", probe], cwd=REPO, env=env).strip().splitlines()[-1])
        summary["engine"] = res
        if res.get("tree") != v:
            raise SystemExit(f"a new build opens on tree {res.get('tree')}, not {v}")
        # 4. catalog
        out = run([sys.executable, "-m", "exilegen.builder.catalog", "--pob", dest, "--corpus", a.corpus,
                   "--out", data_out], cwd=REPO, env=env)
        summary["catalog"] = out.strip().splitlines()[-1][:300]
        # 5. conditions
        run([sys.executable, "-m", "exilegen.scoring.gen_conditions", "--pob", dest, "--out", conds_out],
            cwd=REPO, env=env)
        # 6. graph
        out = run([sys.executable, "-m", "exilegen.builder.mechgraph"], cwd=REPO, env=env)
        summary["graph"] = json.loads(out.strip().splitlines()[-1])
        # 7. check
        chk = ("from exilegen import patch; import json\n"
               "print(json.dumps({'tree_version': patch.data_tree_version(), 'pre_1_0': patch.data_is_pre_1_0()}))\n")
        res = json.loads(run([sys.executable, "-c", chk], cwd=REPO, env=env).strip().splitlines()[-1])
        summary["check"] = res
        if res["tree_version"] != v:
            raise SystemExit(f"builder caches report tree {res['tree_version']}, not {v}")
        if v >= "1_0" and res["pre_1_0"]:
            raise SystemExit("builder still flags builds as pre-1.0")
        # 8. smoke
        if a.smoke:
            run_dir = os.path.join(scratch or os.path.join(REPO, "runs"), f"swap_smoke_{v}")
            smoke = ("import sys, json\nfrom exilegen.builder import runner\n"
                     f"r = runner.run({run_dir!r}, max_jobs={a.smoke}, workers=1)\n"
                     "print(json.dumps(r, default=str)[:2000])\n")
            out = run([sys.executable, "-c", smoke], cwd=REPO, env=env)
            summary["smoke"] = {"run_dir": run_dir, "result": out.strip().splitlines()[-1][:600]}
    finally:
        if staging and a.dry_run:
            staging.undo()
    print(json.dumps(summary, indent=1, default=str))
    log("done" + (" (dry run: no repo changed)" if a.dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
