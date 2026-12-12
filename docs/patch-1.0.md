# Path of Exile 2 1.0.0: what changes for build making

Written 8 Dec 2026 from the 1.0.0 patch notes (posted 7 Dec, amended 8 Dec; launch 11 Dec 2026).
The official page (pathofexile2.com/community/post/683) blocks automated reads, so the notes were read
from two full transcriptions that agree on every number quoted here: poe2way.com/patch-notes/1.0.0 and
exilesbase.com/poe2/patch-notes/1.0.0. A third copy circulating on GitHub
(jackietieu/path-of-exile-2-1.0-patch-notes-en) differs in names and numbers (for example Poison 3 s,
"Weaponmaster" and "Stalker") and looks like the pre-release leak; it is not used.

Machine-readable version: [`exilegen/data/game_1_0.json`](../exilegen/data/game_1_0.json).
Removed and renamed gems: [`exilegen/builder/data/removed.json`](../exilegen/builder/data/removed.json).

## 1. What the builder can and cannot do today

| Area | Status |
|---|---|
| Passive tree | **Blocked.** GGG publishes the 1.0 tree JSON "shortly before launch". pob-redux ships trees up to 0.5 only. The tree solver keeps running on the 0.5 tree, and its results are pre-1.0 until PoB ships the new tree. |
| Duelist and Shadow | **Blocked.** No Knight, Master at Arms, Assassin or Infiltrator nodes in PoB yet. pob-redux v0.8.21 already handles the shared starts (Duelist with Mercenary, Shadow with Monk) on import. |
| New gems and uniques | **Blocked.** About 50 new skills, 70 new supports, 12 new lineage supports and 82+ new uniques are not in PoB data. |
| Removed gems | **Done.** 49 support and skill gems that "can no longer be obtained" are now in `removed.json`, so the builder never offers them. |
| Official 1.0 uniques | **Recorded.** `data/uniques_1_0.jsonl` holds the 22 uniques shown with full text on pathofexile2.com/fullrelease: 12 new, 1 renamed (Benevolence, was Keeper's Oblation) and 9 reworks of PoB 0.5 uniques, with base, mods, requirements and granted skills. Values are one example roll, not ranges. A skeleton that uses one of the 9 reworks gets `uses_reworked_unique`, because PoB scores the old text. |
| Renamed gems | **Recorded.** 33 gem and 5 unique renames are in `removed.json` under `renamed_1_0`. PoB still uses the old names, so the builder keeps them under the old names for now. |
| Locked profiles | **Done.** The Interludes are gone, and with them the Seven Pillars reward (+5% to all elemental resistances). The fresh config no longer grants it, so the 75% resistance floor now has to come from gear. |
| Mechanic constants | **Partly in PoB.** Poison, Bleed, Ignite, Exposure, Critical Weakness and Armour Break numbers changed. These live in PoB's Lua data. PoB-PoE2 0.24.0 dev (8909711e, pinned in the pob-redux fork since 10 Dec 2026) already carries 1.0 Critical Weakness, Withered and Fully Broken Armour 25%, plus PoE2 triggers and leech. The rest waits for PoB's 1.0 update; `game_1_0.json` only records them. |

### What the builder itself applies under 1.0 rules (`exilegen/patch.py`)

PoB's numbers stay untouched. These are changes to code we own, driven by `builder_rules` in `game_1_0.json`.
`EXG_GAME_RULES=0.5` turns them all off to reproduce an old run.

| Part | 1.0 change |
|---|---|
| Mechanics graph (`builder/mechgraph.py`) | Token weights: Bleed ×1.6, Poison ×1.3, Exposure ×1.2, Freeze ×1.25, Pin ×1.15, Ignite, Armour Break and Withered ×1.1; crit ×0.7, the three charge types ×0.8, Volatility ×0. The five removed ascendancy notables leave the graph. Chains through a reworked notable score ×0.6. Every chain records its reasons under `patch`. `chains.json` is regenerated. |
| Energy model (`scoring/energy.py`) | Threshold share is capped at 100% (patch notes: "The percentage is capped at 100%"). Ignite counts as 100% of the hit (5 s at 20%/s; was 80%). |
| Trigger feeder choice (`optimise/triggers.py`) | Uses the same cap, so a slow hard-hitting feeder no longer beats a fast one beyond the enemy's threshold. |
| Pre-1.0 flags (`builder/archive.py`) | Each build gets `unverified:pre1_0:<flag>` and ranks in tier 1 (kept, below verified). Sources: removed or renamed gems actually socketed, renamed uniques, reworked ascendancy notables or keystones, and a tree audit of the final allocated passives. The audit flags crit nodes on a build that crits, poison or bleed chance on a build that poisons or bleeds, +max charges, Volatility, and radius jewels. Old archives get the gem, unique, notable and keystone flags when replayed. |
| Report | Shows the game rules and tree version, and a table of pre-1.0 flags. |
| Tree version | `catalog`, `pobdata` and `gen_conditions` read the newest PoE2 `TreeData/<v>` PoB ships, instead of a hard-coded `0_5`. `tree.json` records `tree_version`. A mutation does not inherit a parent's passive tree grown on another tree version. |

### Creator-meta learnings (10 Dec 2026)

From the pre-launch creator research (project folder `research/meta-1.0/`). These are priors and targets, not
results: every build is still scored on PoB numbers, and the first 1.0 ladder snapshot should replace them.

| Part | Change |
|---|---|
| Token weights | Poison ×1.3 → ×1.5, Exposure ×1.2 → ×1.3, Freeze ×1.25 → ×1.3 (creators build on poison, lightning + cold Exposure and freeze-consume); new block ×1.15 (Shield Wall) and flask ×1.15 (flasks 2-3× stronger). Bleed stays ×1.6 but is marked patch-only: no creator starter uses it. |
| Nerf flags (`builder_rules.nerfed_1_0`) | Whirling Assault, Ice Shot, Spark, Comet, Cast on Critical, Twister, Sorcery Ward, Advanced Gemology and Hollow Form Technique: a skeleton using one gets `unverified:pre1_0:uses_1_0_nerfed_piece`, since PoB 0.5 data still shows their old strength. |
| Support prior (`builder_rules.support_prior`, `builder/synth.py`) | After the single-support screen, up to 4 supports from the main skill's creator links, then ladder staples (Magnified Area, Prolonged Duration, Efficiency, Concentrated Area, Elemental Armament, Projectile Acceleration), join the beam pool even when the pinnacle screen ranks them low. They still have to win in the scored sets. Our picks matched ladder staples with a median Jaccard of only 0.11. |
| Idea source `creator_meta` (`builder/skeletons.py`, `builder/data/creator_meta.json`) | 13 creator picks buildable on 0.5 data (Shield Wall Warbringer/Smith, Galvanic Rounds crossbow, Lightning Arrow Deadeye, four poison/Concoction Pathfinders, Lightning Spear Amazon, Infernalist hounds, Contagion Lich, Fireball, Chronomancer freeze, Whirling Assault Invoker). Weight 0.12 next to the other sources; off under `EXG_GAME_RULES=0.5`. |
| Floors (`scoring/floors.py` `FLOORS_1_0`, the default under 1.0 rules) | Hard floors unchanged (0.5 ladder p25, provisional). Targets: chaos res 60 (was 30), two mitigation layers (was one), elemental over-cap +10 against Exposure, Chaos Inoculation at ≥ 5k ES. Targets are reported, never exclude a build. |
| Unarmed skills | `catalog.weapon_ok` accepts "Unarmed" for skills PoB lists with weapon type "None" (Concoctions), which the generator already chose but then rejected. |

On the existing archives, replaying under 1.0 rules flags 23 of 64 feasible builds in `one_button` and 8 of 22 in
`open`. Most of them socket Inexorable Critical, Pinpoint Critical, Bleed III or Poison II.

The rule until the PoB data update lands: every PoB number is a 0.5 number. Builds that lean on
something 1.0 removed are flagged as "pre-1.0, unverified" (see `builder_flags` in `game_1_0.json`).
They are not dropped.

## 2. Mechanics

- **Crit is much harder to scale.**
  - Almost all increased Critical Hit Chance is gone from the passive tree. Those nodes became conditional crit damage or Critical Damage Bonus.
  - Crit chance no longer rolls on jewels.
  - Crit chance mods on martial weapons are now local increased crit (T1 57–66% increased, was +4.41–5% base).
  - Gloves can now roll crit chance but no longer Critical Damage Bonus.
  - **Critical Weakness** now adds +1% to *total* crit chance per stack, so increased crit no longer scales it. Duration is 8 s (was 4 s), and the stack cap is 10 (was 20).
  - The Ambush support became Find Weakness, which applies 5 Critical Weakness against full-life enemies.
- **Ailments are harder to apply but hit harder.**
  - Chance to Poison and chance to Bleed are gone from the tree, jewels and corrupted implicits. Bleed I–IV, Poison I–III and Incision are removed.
  - **Poison** base duration is 4 s (was 2 s). New **Necrotic Poison** ignores the stack limit, and gas clouds now apply a single Necrotic Poison.
  - **Bleed** magnitude is 30% of the hit (was 15%). Duration on monsters is 8 s (was 5 s).
  - **Ignite** duration is 5 s (was 4 s), and Wildfire-style spreads happen every 0.5 s (was 1 s).
- **Exposure** is −30% elemental resistance (was −20%).
- **Armour Break** and Fully Broken Armour last 15 s (was 12 s). Fully Broken and Sundered each add 25% physical damage taken (was 20%). Break, Blind, Daze and Impale sources are gone from the tree.
- **Impale** is easier to inflict, with new tree scaling. Max stacks are 20 (was 60). Extracting an Impale from a poisoned target explodes, for 1.5 m and unscalable damage. Hits that can Impale can never extract it.
- **Freeze and Pin** can be consumed several times before they end: once on normal and magic enemies, twice on rares and 3 times on uniques. Freeze-consume payoffs (Snap, Snipe, Ice-Tipped Arrows) get much more value per freeze on bosses.
- **Opening Blows** replaces many "enemy on full life" conditions. An enemy counts at 65% life for normal, 80% magic, 90% rare and 95% unique.
- **Withered** now means 5% increased damage over time taken (was chaos damage taken), up to 10 stacks.
- Other changes:
  - Jagged Ground has a base 4 s duration and slows enemies by 40%.
  - Combo always decays after 6 s.
  - Volatility is removed from the game.
- **Charges.** Every +max charge node is gone from the tree except the old +2 notables, which now give +1.
- **Charms.** Up to 6 charm slots (was 3). Belt implicits give +1–2 slots (was 1–3).
- **Flasks** got roughly 2–2.5× on tree recovery and charge nodes. "During flask effect" bonuses now last a fixed duration.
- **Corrupted Blood** was reworked. It is now stored "extra life loss" that doubles incoming life loss, capped at half of max life.
- **Spirit buffs** (Rite of Passage and others) were reworked: Owl, Serpent, Primate, Bear, Boar, Ox, Wolf, Stag and Cat.
- **Minions.**
  - Companions revive in 15 s; other minions still revive in 7.5 s.
  - Archon of Undeath's 25% more damage now applies to undead minions only.
  - Spectre and Tamed Beast damage was standardised, which fixes large over- and under-scaling.
- **Dual wield.** Attacks that hit with both weapons use the average attack speed of the two.
- **Total Attack Time** became Added Attack Time, so those skills now scale fully with attack speed.

## 3. Passive tree (data not public yet)

- **Jewel sockets.** There are now 63, moved off the attribute highways to sit behind notables. Every radius jewel covers 30% less area, existing items included.
- **New nodes:**
  - 140 Duelist and 166 Shadow nodes.
  - 31 Huntress, 22 Fissure, 37 Totem, 23 Physical spell and Pin, 23 Mana flask, 35 Flask and 12 Decay nodes.
  - 8 Ignite-speed nodes in the Mercenary area.
- **New keystones:**
  - Emergency Aid
  - Trarthan Ingenuity (grenades with any martial weapon)
  - Arcane Archery (wand with a bow)
  - Withering Disintegration
  - Indomitable Will
  - Embrace the Night (Nightguard instead of Spirit)
- **Reworked keystones:** Pain Attunement, Unwavering Stance, and Dance with Death (moved to the Duelist area).
- Every character gets a free full respec.

## 4. Ascendancies

- **New:** Knight and Master at Arms (Duelist). Assassin and Infiltrator (Shadow).
- **Biggest changes to existing ones:**
  - **Infernalist.**
    - Pyromantic Pact was reworked into a skill.
    - Loyal Pack (+2 hounds), Vassal of K'Tash (Demon Magus) and Infernal Covenant were added.
    - Beidat's nodes reserve 33% life (was 25%).
    - Bringer of Flame, Grinning Immolation and Seething Body were removed.
  - **Blood Mage.**
    - Dominion of Blood (Dominate) was added.
    - Blood Barbs became Exsanguinate, and Sanguine Tides became Blood Reservoir.
    - Gore Spike was removed.
  - **Acolyte of Chayula.**
    - Order of the Keepers (a quarterstaff companion), Shared Teachings and Herald of the Dreamer were added.
    - Unravelling became multi-choice, with chaos damage contributing to freeze, ignite or shock.
    - Inner Turmoil was removed.
  - **Pathfinder.** All concoctions are much stronger (Explosive Concoction effectiveness is 100–408%, was 70–185%). Two new tameable beasts.
  - **Invoker.** I am the Blizzard and I am the Thunder are 15% (was 10%). Unbound Avatar gives 50% more elemental damage.
  - **Gemling Legionnaire.** Advanced Thaumaturgy quality effects were redone, and Arc was nerfed again on 8 Dec.
  - **Witchhunter.** The Sorcery Ward cap is 5,000 (was 32,000).
  - **Oracle.** Forced Outcome was nerfed.
  - **Martial Artist.** Way of the Stone glove mods were nerfed.
  - **Smaller buffs:** Warbringer, Smith of Kitava and Titan.
- Multi-choice ascendancy nodes must be picked again on existing characters.

## 5. Gems

- **Support gem tiers and level requirements changed.** The upstream PoB notes say tier 1 supports now need level 1 and lineage supports need level 65.
- **Removed:**
  - Penetration supports (Cold, Fire and Lightning merged into the new Elemental Penetration).
  - Inexorable Critical I/II, Pinpoint Critical, Bleed I–IV, Poison I–III and Armour Break I–III.
  - Pin II/III, Syzygy, Volatility and Refutation.
  - The full list is in `removed.json`.
- **Renamed or reworked (examples):**
  - Ambush became Find Weakness.
  - Inhibitor became Charge Inhibitor.
  - Elemental Armament III became Elemental Conflux.
  - Mirage Archer became Projected Mirage.
  - Galvanic Shards and Shockburst Rounds swapped roles.
- **Support behaviour:**
  - Supports with triggered damage now socket into both attacks and spells.
  - Supports no longer assume attacks hit, so Hollow Form and trap throws lose many supports.
- **Changes to things the builder currently likes:**
  - **Cast on Critical**: a hidden Energy multiplier was removed. Combined with the tree crit removal and the Spark nerf (a projectile can hit the same target only once per 1 s, was 0.66 s), the Spark → Cast on Critical → Comet/Arc 1-button family takes a large hit.
  - **Cast on Elemental Ailment**: ignite Energy now scales with ignite magnitude and duration (buff).
  - **Rakiata's Flow** (one of the most-missed picks) now supports only Empowered skills.
  - **Comet, Skyfall and Lightning Conduit**: base cast time 2.4 s, replacing 1 s + 1 s total.
  - **Arc**: base damage up about 50%, Infused bonus 100% (was 200%).
  - **Snap, Snipe and Ice-Tipped Arrows** gain from multi-consume Freeze.
  - **Flicker Strike**: shorter re-target range.
  - **Twister**: nerfed.
  - **Killing Palm**: capped at 2–4 extra dashes.
  - **Fireball and Firestorm**: buffed.
  - **Eye of Winter**: heavily nerfed.
  - **Hexblast**: can now fire early, for 65% less damage.
  - **Contagion, Essence Drain and Herald of Plague**: reworked around Decay and the new poison rules.

## 6. Items

- **Weapons.**
  - Two-handed martial weapons deal 1.3× one-handed damage (was 1.4×). Two-handed flat damage mods are about 9% lower.
  - Many mace, spear, quarterstaff and crossbow attack speeds were cut by 0.05–0.1, with a few buffs.
- **Casters.**
  - The staff +level to spell skills mod is +4 at most (was +6) and is now a prefix.
  - Staff, wand and focus increased-damage prefixes become *more* multipliers with lower values.
  - Cast speed tiers are lower everywhere.
  - Amulet spell damage T1 is 39–45% (was 27–30%). Ring elemental and chaos damage T1 is 35–40%.
- **Defence.** Body armour T1 life is +225–250 (was +200–214). Item quality cap is 50% (was 40%).
- **Jewels.** Narrower ranges. No crit chance, bleed, blind, daze, incision or poison chance. No weapon-specific attack speed or crit damage mods.
- **Runes.** Elemental runes in a wand or staff give 12–18% extra damage (was 6–12%). Iron Rune gives 25–60% spell damage. Body and Mind Rune leech is up.
- **Shields** are split into Tower Shields, Crest Shields and Targes. Targes grant Raise Shield Parry.
- There are 120+ new base types and 82+ new uniques.
- Many unique reworks change only new drops, or need a Divine Orb to update.

## 7. What this means for the corpus

- The ladder corpus (Forbidden Rites, 0.5) is now a **pre-1.0 baseline**.
  - Its power figures overstate crit, tree-poison and tree-bleed builds and anything leaning on max-charge nodes or radius jewels.
  - They understate ailment builds that already had their own inflict chance.
- The "most missed supports" and "under-played strong options" lists need a second look after the PoB update. Rakiata's Flow, Cast on Critical feeders and Skyfall all changed.
- Collect a fresh poe.ninja corpus once the Conquerors of Wraeclast ladder settles, about one to two weeks after 11 Dec. Re-run the evaluation on the PoB build that carries the 1.0 tree.

## 8. To do when PoB ships 1.0 data

**Done 12 Dec 2026.** pob-redux was already on PoB 0.25.0 with the 1.0 tree. `swap_tree.py --skip-sync` rebuilt
the builder data from it: tree `1_0`, 27 ascendancies including Knight, Master at Arms, Assassin and Infiltrator,
and 38 keystones including the six new ones. The pre-1.0 flags are now off. PoB 0.25.0 still has the 0.5 gem and
unique lists (838 skills, 433 uniques), so new gems and uniques arrive with a later PoB.

One command runs steps 1 to 4 below and checks each one:

```sh
# real swap (PoB checkout already has TreeData/1_0)
python3 scripts/swap_tree.py --pob-src ../PathOfBuilding-PoE2 --pob-redux ../pob-redux --version 1_0 --smoke 4
# before PoB ships it: stage a tree exported from the game files (folder with tree.lua + tree.json)
python3 scripts/swap_tree.py ... --tree-from /path/to/export/1_0
# rehearsal, no repo changes: a copy of the 0.5 tree stands in for 1_0
python3 scripts/swap_tree.py ... --tree-from ../PathOfBuilding-PoE2/src/TreeData/0_5 --dry-run --smoke 2
```

The script runs these steps in order: stage, then pob-sync with `--tree-assets`, then an engine probe (a new build must open on
`1_0`), then the catalog rebuild, the conditions scan, the mechanics graph, a check that `patch.data_is_pre_1_0()`
is False, and an optional smoke run. The rehearsal passed on 10 Dec 2026: all 8 steps passed, and a 2-job smoke run on the stand-in
tree produced builds with no pre-1.0 flags. The real swap writes pob-redux's `trees/poe2/1_0` and `art.json`, so it
still needs a pob-redux commit and its golden check.

1. Bump pob-redux to the upstream release that carries the 1.0 tree and gem data (the fork pins PoB-PoE2 in
   `pob-sync.toml`; fetch `upstream` first and drop any `patches/poe2/` that upstream PoB has merged). Add `trees/poe2/1_0`.
   The engine already opens new builds on PoB's latest tree.
2. Rebuild `builder/data/{skills,tree,uniques,parsed_mods}.json` from it (`python3 -m exilegen.builder.catalog --pob ...`).
   `tree.json` then records `"tree_version": "1_0"`, and the pre-1.0 flags and tree audit switch off on their own.
   Drop the `renamed_1_0` gems whose old names disappear. Re-run `python3 -m exilegen.builder.mechgraph`.
3. Re-run `scoring/gen_conditions.py`. New conditions to cover: Opening Blows, Critical Weakness stacks, multi-consume Freeze and Pin, Decay, Necrotic Poison, and Nightguard.
4. Re-check the energy model against PoB's new Cast on Critical and Cast on Elemental Ailment numbers.
5. Re-run the smoke and one-button runs, and compare them with the 0.5 archive.

### Launch-day update (11 Dec)

From `docs/creator-meta-1.0-launch.md`, still pre-launch evidence:

- **Seeds** (`builder/data/creator_meta.json`): dropped Spiral Volley Pathfinder and Fireball. Galvanic Rounds now seeds only Tactician and Witchhunter. Whirling Assault moved to Martial Artist, Chronomancer uses Ice Nova, and Concoction Pathfinder adds Acidic Concoction. New seeds: Permafrost Bolt Witchhunter, Stormblast Bolts Tactician, Ice Shot Deadeye, Falling Thunder Martial Artist, Poisonburst Arrow Chayula and Essence Drain Infernalist.
- **Token weights:** Bleeding 1.6 → 1.2, because the bleed-chance supports were removed. Frozen 1.3 → 1.4.
- **Nerf flags:** added Grim Pillars and Supporting Fire, both in Maxroll's RIP tier. Dropped Ice Shot: its 7 shards are a changed value, not a dead archetype.
- **Not seeded:** Infiltrator traps, Master at Arms Cyclone, Eclipse Assassin and Squire Knight. PoB 0.24.0 parses only about a third of these ascendancies' lines and none of their granted skills.
