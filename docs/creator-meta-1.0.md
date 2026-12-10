# Creators bet on buffed bases, ailments and built-in defence

**There is no Path of Exile 2 1.0 meta yet.** Version 1.0 (Conquerors of Wraeclast) launches on **11 December 2026 at 11:00 PST** ([PoE Vault](https://www.poe-vault.com/poe2/news/path-of-exile-2-1-0-release-date-platforms-and-everything-ggg-has-confirmed-for-december-11); [RPG Site](https://www.rpgsite.net/news/21188-path-exile-2-reaches-its-10-full-release-on-december-11)). This report was written on 10 December, so it has no 1.0 ladder, no poe.ninja 1.0 snapshot, no tested guide and no Path of Building (PoB) 1.0 tree to draw on. Everything called "1.0 meta" below is one of two things: a pre-launch prediction by creators and guide sites, or the 0.5 Forbidden Rites data that serves as the baseline. Within those limits the predictions agree on several points. The likely winners are skills whose base numbers rose and that don't need crit: Shield Wall (Smith of Kitava or Warbringer), Galvanic Rounds crossbows, Lightning Arrow Deadeye, poison and Concoction Pathfinder, and Infernalist hounds and Demon Magus. Ailments are expected to rise, especially poison, freeze-consume and Exposure. The Frostbolt/Spark → Cast on Critical → Comet loop is expected to fall, as are Gemling stat-stacking, Ice Shot and Sorcery Ward. Creators also rate builds with defence built into the skill or ascendancy as "low risk" and evasion-only builds as "medium risk". For our engine, the most useful learnings are about calibration, not discovery:

- seed the support beam with creator and ladder staples, which addresses our 0.11 support-overlap problem;
- move the graph token weights towards poison, freeze and Exposure;
- add pre-1.0 flags for about ten specific nerfs;
- ship a 1.0 floors preset that requires over-capped resistance, more chaos resistance and two mitigation layers;
- make budget tiers and a league-start scenario first-class.

All of these are prior or weight changes. None are verified PoB scores until PoB ships 1.0 data, and the whole picture should be re-run 1–3 weeks after launch.

**Evidence labels used throughout:**

- **[1.0 patch-notes fact]**: from the 1.0.0 patch notes (posted 7 Dec, amended 8 Dec), read through secondary transcriptions and our corpus note.
- **[1.0 pre-launch creator prediction]**: creator, guide-site or press theorycraft made before launch.
- **[0.5 older baseline]**: Forbidden Rites ladder data, 0.5.5 guides or our engine's 0.5 runs.

Statements about how our engine is built are descriptions of current code, not game claims.

## Two layers of evidence stand in for a ladder that starts tomorrow

poe.ninja's league index on 10 December lists only Standard, private leagues and the old Forbidden Rites and Runes of Aldur leagues. No 1.0 league appears in it, and the builds page returns 403 to automated fetches **[0.5 older baseline]** ([poe.ninja index-state](https://poe.ninja/poe2/api/data/index-state)). Maxroll's league-starter tier list is still labelled 0.5.5 (last updated 3 Nov 2026). Only six Maxroll guides have been relabelled for 1.0: Spiral Volley Poison Pathfinder, Poisonburst Arrow Pathfinder, Thorns Ritualist, Lightning Spear Amazon, Shield Wall Warbringer and Shield Wall Titan ([Maxroll build guides](https://maxroll.gg/poe2/build-guides)). Every Sorceress, Witch, Druid and minion guide still carries a 0.5.5 label. The usable 1.0 signal therefore comes from four places:

- per-class starter roundups by GetRekt and Evergamer, which in turn draw on CrimsonCasts' 9 Dec tier list and a Nova Gaming patch-notes video;
- view counts on the poebuilds.cc aggregator;
- AOEAH's class guides;
- the Gamemeca preview.

Several gold- and boosting-seller blogs also publish "1.0 tier lists". Some of them reuse 0.5.5 data or cite nodes that 1.0 removes, so they are weighted low here ([MTMMO](https://www.mtmmo.com/news/2370--poe-2-10-tier-list--best-class--builds-for-league-start); [GamsGo](https://www.gamsgo.com/blog/poe2-tier-list)).

The 0.5 ladder is still worth knowing, because the engine's priors were built on it. On poe.ninja's last Forbidden Rites snapshot (2026-11-13, n = 124,124), **Gemling Legionnaire held 32.4%**, followed by Martial Artist (10.6%), Oracle (7.3%), Disciple of Varashta (7.2%), Spirit Walker (6.8%) and Deadeye (6.0%) **[0.5 older baseline]** ([corpus overview.json](file:///mnt/project-files/corpus/poe2/overview.json)). The top 1,000 characters on GGG's experience ladder looked very different. Ritualist had 12.6% there against 1.7% overall, Tactician 9.0%, Lich 6.3% against 1.5%, and Pathfinder 6.1% against 1.4%. Oracle (2.6%), Deadeye (1.9%) and Stormweaver (0.8%) were under-represented at the top **[0.5 older baseline]** ([cfnboost](https://cfnboost.com/blog/path-of-exile-2/tier-lists/poe-2-tier-list)). This is the most important structural lesson the 0.5 data offers. Guide popularity, ladder popularity and top-end strength are three different distributions, and the experience ladder rewards clear speed. Creator 1.0 picks track the first distribution, our corpus prior tracks the second, and our objective tries to measure the third.

0.5 usage also shows how generic the support layer was:

- **Supports:** Magnified Area II was on **82.0%** of characters, Cooldown Recovery II 71.6%, Prolonged Duration II 68.5% and Efficiency II 55.6%.
- **Keystones:** CI was on 21.9% and Mind Over Matter on 16.4%. These ran alongside the Gemling package (Gem Studded 28.7%, Implanted Gems 25.1%).
- **Uniques:** Mageblood appeared on 39.3%.

All of these figures are **[0.5 older baseline]** ([corpus overview.json](file:///mnt/project-files/corpus/poe2/overview.json)).

## Creators converge on skills whose base numbers rose

The table below combines the per-class picks. Every row is a **[1.0 pre-launch creator prediction]** unless marked otherwise. The "driver" column gives the **[1.0 patch-notes fact]** that the creators cite.

| Archetype (ascendancy) | Who picks it | Patch driver [1.0 patch-notes fact] | Risk / dissent |
|---|---|---|---|
| Shield Wall + Boneshatter (Smith of Kitava / Warbringer) | LexD via GetRekt; Evergamer "Start", presumed S; GeekyInc #2; Maxroll relabelled for 1.0 | Attack time 1.25 → 1 s; Smith Living Weapon 50% more; Warbringer block nodes 6 → 8%; Wooden Wall 20 → 30% | Low risk. LFCarry rates Warbringer C ([LFCarry](https://lfcarry.com/guides/poe2-tier-list)) |
| Galvanic Rounds + Permafrost Bolts crossbow (Mercenary) | BigDaddy via GetRekt; Evergamer A ("Wait") | Galvanic 10–36% → 30–190%; ammo reloads in background; Galvanic and Shockburst names swapped | Stormblast detonation only at gem tier 11 |
| Lightning Arrow + Lightning Rod (Deadeye) | Fubgun; GetRekt's "closest thing to a consensus pick" | LA attack speed 90 → 100% | CrimsonCasts rates it lowest of the bow builds |
| Poison / Concoction (Pathfinder) | Maxroll (first guides updated); Evergamer "Start" A; GeekyInc "new pick" | Poison 2 → 4 s; Gas Arrow 147–281% → 307–876%; Explosive Concoction 100–408%; Sustainable Practices 60% | Was C tier in 0.5.5 **[0.5 older baseline]** |
| Whirling Assault / Hollow Form (Martial Artist), Glacial Cascade (Invoker) | ronarray; Evergamer A ("Wait"); GeekyInc "medium risk" | WA +1.5 s added attack time, no area per level; Hollow Form loses Power Charges; Unbound Avatar 40 → 50% | Guides still list removed crit supports |
| Cyclone + Worldcutter (Duelist: Knight / Master at Arms) | ronarray; FGKorbyn21 (114k views); P4wnyhof | New class; Dance with Death reworked around Parry | Unrated; Master at Arms details thin |
| Eclipse Assassin / Trap Infiltrator (Shadow) | Lazy Exile, SiahZ (67.4k); Fubgun traps (171k) | New class; Embrace the Night → Nightguard | "Strong but demanding" |
| Demon Magus / hounds (Infernalist) | Nihilus_Ancients, LordGrimPOE, KadachiPOE2; AOEAH | Vassal of K'Tash, Loyal Pack (+2 hounds), 3 commandable hounds; Bringer of Flame removed | Pact mana-stacker is an expensive endgame build |
| ED / Contagion Lich; Exsanguinate Blood Mage | AOEAH ("safest default" Lich) | Contagion/ED/Herald of Plague reworked around Decay; Blood Barbs → Exsanguinate; Dominion of Blood | Contagion now spreads to one enemy; Lich mana flagged |
| Freeze-consume Chronomancer; Spark Stormweaver | AOEAH | Freeze consumed 1/1/2/3 times; Spark once per target per 1 s | Chronomancer "not the easiest league start" |

Sources: [GetRekt starters](https://www.getrekt.com/news/poe2-1-0-league-starter-builds-every-class/); [Evergamer starters](https://poe2.evergamer.com/best-1-0-starter-build-for-each-class-as-of-dec-9-2026); [GeekyInc](https://www.geekyinc.com/path-of-exile-2-best-league-starter-builds-1-0/); [poebuilds.cc](https://www.poebuilds.cc/poe2); [AOEAH Witch](https://www.aoeah.com/news/4974--poe-2-10-best-witch-builds-conquerors-of-wraeclast); [AOEAH Sorceress](https://www.aoeah.com/news/4960--poe-2-10-sorceress-best-ascendancy--builds-guide); [Maxroll Everything New](https://maxroll.gg/poe2/news/everything-new-in-path-of-exile-2-1-0).

The shared logic is visible. The rising attack picks all received **flat skill-level buffs that do not depend on crit**. The 1.0 patch also removed almost all increased crit chance from the tree and jewels, which makes skill base damage the main lever left **[1.0 patch-notes fact]** ([GetRekt patch summary](https://www.getrekt.com/news/path-of-exile-2-1-0-patch-notes-biggest-changes/)).

The second shared thread is **lightning-plus-cold pairing**: Frost Bomb with Lightning Arrow, and Permafrost Bolts and Ice Bite with Galvanic Rounds. This lines up with Exposure moving from −20% to −30% and with Freeze becoming consumable several times **[1.0 patch-notes fact]** ([ExilesBase 1.0.0](https://exilesbase.com/poe2/patch-notes/1.0.0)). The guides do not state that link themselves, so the connection is our reading.

Minion builds are clustering on **ascendancy-granted minions** rather than generic gems:

- Demon Magus and hounds on Infernalist;
- Djinn on Disciple of Varashta;
- Squire on the new Duelist, where Jorgen's Strength-stacking Squire Knight leads the 1.0 minion view counts at 36.1k;
- Manifest Weapon on Smith of Kitava.

All four are **[1.0 pre-launch creator prediction]** ([poebuilds.cc minion](https://www.poebuilds.cc/poe2/minion)).

The fallers are just as consistent. The 0.5.5 A-tier loop Frostbolt → Cast on Critical → Comet on Oracle, Disciple of Varashta and Stormweaver **[0.5 older baseline]** ([Maxroll tier list](https://maxroll.gg/poe2/tierlists/league-starter-build-tier-list)) takes several hits at once **[1.0 patch-notes fact]**:

- Cast on Critical loses its hidden Energy multiplier;
- tree crit is gone;
- Comet gets a 2.4 s base cast time;
- Spark is limited to once per target per second.

Other fallers, also **[1.0 patch-notes fact]**:

- Ice Shot is fixed at 7 shards.
- Gemling's Advanced Gemology takes "heavy reductions".
- Sorcery Ward is capped at 5,000, which GetRekt's author calls "not a nerf, that's a demolition".
- Volatility and Catharsis are deleted.

Sources: [Evergamer](https://poe2.evergamer.com/best-1-0-starter-build-for-each-class-as-of-dec-9-2026); [Gamemeca](https://www.gamemeca.com/en/view.php?gid=1785187); [GetRekt patch summary](https://www.getrekt.com/news/path-of-exile-2-1-0-patch-notes-biggest-changes/).

Three disputes are worth keeping as explicit uncertainty in the engine rather than resolving now:

- **Supporting Fire Tactician:** CrimsonCasts rates it F, while Nova Gaming still calls it S.
- **Totem Oracle and Disciple of Varashta:** Gamemeca expects them to be treated "rather harshly", while boosting sites call them the "safest" starters.
- **ED/Contagion Lich:** AOEAH calls it "safest" even though its core skills were reworked.

All three are **[1.0 pre-launch creator prediction]** ([Evergamer](https://poe2.evergamer.com/best-1-0-starter-build-for-each-class-as-of-dec-9-2026); [Gamemeca](https://www.gamemeca.com/en/view.php?gid=1785187); [epiccarry](https://epiccarry.com/blogs/poe-2-league-starter-builds/)).

## Supports stay generic while uniques fade from starter lists

Readable 1.0 gem setups are partial, but they repeat a short list of supports **[1.0 pre-launch creator prediction]** ([GetRekt starters](https://www.getrekt.com/news/poe2-1-0-league-starter-builds-every-class/)):

| Build | Gem setup |
|---|---|
| Lightning Arrow Deadeye | Innervate and Elemental Armament I on LA; Concentrated Area on Lightning Rod |
| Shield Wall | Impact Shockwave and Fire Attunement on Boneshatter |
| Whirling Assault Martial Artist | Rage, Efficiency, Ancestral Call, Elemental Armament |
| Galvanic Rounds crossbow | Ice Bite on Permafrost Bolts |

Grim Pillars totem builds run Urgent Totems, Magnified Area II and Efficiency II **[0.5 older baseline]** ([RPGStash](https://www.rpgstash.com/blog/poe-2-druid-builds)).

The 1.0 patch also changes how supports behave **[1.0 patch-notes fact]** ([Maxroll Everything New](https://maxroll.gg/poe2/news/everything-new-in-path-of-exile-2-1-0)):

- Supports adapt to spell or attack.
- The elemental penetration supports merge into a single Elemental Penetration.
- Chain no longer penalises the first hit.
- Pinpoint Critical and Inexorable Critical are removed, yet some creator guides still list them.

Readable guides name almost no uniques for 1.0. Most caster and minion starters are explicitly "no uniques required" (Grim Pillars Oracle, ED/Contagion Lich) **[1.0 pre-launch creator prediction]** ([MTMMO](https://www.mtmmo.com/news/2370--poe-2-10-tier-list--best-class--builds-for-league-start); [AOEAH Witch](https://www.aoeah.com/news/4974--poe-2-10-best-witch-builds-conquerors-of-wraeclast)). The uniques that are named split into two groups:

- **Build enablers:** Turtle Charm (Shield Wall), Plaguefinger (elemental poison Pathfinder), Bones of Ullr (minion count) and Svalinn (block cap to 75%).
- **Chase items:** Headhunter and Mageblood.

Sources: [GeekyInc](https://www.geekyinc.com/path-of-exile-2-best-league-starter-builds-1-0/); [Maxroll Poisonburst Arrow](https://maxroll.gg/poe2/build-guides/poisonburst-arrow-pathfinder); [Maxroll Defence Guide](https://maxroll.gg/poe2/getting-started/defence-guide).

Several popular defensive uniques were cut **[1.0 patch-notes fact]**: Decree of Loyalty to 100–200% (from 200–300%) and Forgotten Warden to 150–200% ([ExilesBase](https://exilesbase.com/poe2/patch-notes/1.0.0)).

New keystones include Embrace the Night, which grants a Nightguard pool instead of Spirit, and Withering Disintegration. Dance with Death has been rebuilt around Parry **[1.0 patch-notes fact]** ([CFNBoost](https://cfnboost.com/blog/path-of-exile-2/guides/poe-2-best-class-1-0)). No readable guide yet shows uptake of Indomitable Will, Trarthan Ingenuity or Arcane Archery.

Gear rules changed in ways the engine's gear templates encode directly. All of the following are **[1.0 patch-notes fact]** ([Waypost 1.0](https://waypost.gg/poe-2/patch-notes/1-0); [Evergamer patch notes](https://poe2.evergamer.com/1-0-patch-notes)):

- **Caster weapons:** staves drop to +4 to all spell gems (from +6), wands to +3 and foci to +1, and these mods become prefixes. Spell and elemental damage prefixes become "more" multipliers.
- **Body armour:** T1 life is now +225–250.
- **Item slots and quality:** charm slots rise to 6 and the quality cap to 50%.
- **Jewels:** jewel sockets now sit behind notables, and radius jewels cover 30% less area.

GGG says the caster modifier values "have not been finalised" ([Evergamer patch notes](https://poe2.evergamer.com/1-0-patch-notes)). Caster power at launch is therefore the least stable part of the whole picture.

## Defence moves from free layers to gear-bought layers

1.0 removes or weakens several layers that 0.5 builds got for free **[1.0 patch-notes fact]** ([GetRekt patch summary](https://www.getrekt.com/news/path-of-exile-2-1-0-patch-notes-biggest-changes/); [Waypost 1.0](https://waypost.gg/poe-2/patch-notes/1-0)):

- The Seven Pillars +5% all-resistance reward disappears with the Interludes, so the 75% cap must come entirely from gear.
- Exposure now subtracts 30% resistance.
- Sorcery Ward's barrier drops from 32,000 to 5,000.

It adds others in their place. Flask passives are about 2–3× stronger and flask charge gain rises to 0.25/s, with GGG saying flask sustain should rival leech. Pathfinder's Sustainable Practices turns 60% of evasion into elemental damage reduction.

Guides give few new numbers, but the rules they publish are consistent:

| Defence | Guide rule | Label and source |
|---|---|---|
| Elemental resistance | 75% hard | [Maxroll Defence Guide](https://maxroll.gg/poe2/getting-started/defence-guide), updated for 1.0 on 9 Dec |
| Chaos resistance | About 60%+ in the endgame unless on CI; 75% is "fully capped" | [Maxroll Minion Army Shaman](https://maxroll.gg/poe2/build-guides/minion-army-shaman-build-guide); [Maxroll Defence Guide](https://maxroll.gg/poe2/getting-started/defence-guide) |
| Chaos resistance, Lightning Arrow Deadeye | 30–50% acceptable | **[0.5 older baseline]**, Fubgun via [Mobalytics](https://mobalytics.gg/poe-2/builds/lightning-arrow-farmer-fubgun) |
| Chaos Inoculation | Take only after about 5–6k ES, around level 83 | [Maxroll Minion Army Shaman](https://maxroll.gg/poe2/build-guides/minion-army-shaman-build-guide) |
| Deflection | On at least two gear items for evasion builds | **[0.5 older baseline]**, [Maxroll Storm Wave](https://maxroll.gg/poe2/build-guides/hollow-focus-storm-wave-martial-artist-build-guide) |
| Armour | Sized as a multiple of the hit (24× ≈ 66%, 36× ≈ 75% reduction) | [Maxroll Defence Guide](https://maxroll.gg/poe2/getting-started/defence-guide) |
| Red-glow boss slams | Must be dodged; no stat total survives them | [Guides-Factory](https://guides-factory.com/guides/poe2-defences-guide) |

Creators' risk ratings follow the same logic. Shield Wall, with block plus Turtle Charm plus totem redirection, and Pathfinder, with flasks plus evasion conversion, are "low risk". Evasion-reliant Ice Shot Deadeye and Martial Artist are "medium risk", and Ice Shot is called "the most fragile build here if caught" **[1.0 pre-launch creator prediction]** ([GeekyInc](https://www.geekyinc.com/path-of-exile-2-best-league-starter-builds-1-0/)).

For comparison, our floors sit at the 0.5 p25 values **[0.5 older baseline]** ([floors.py](https://github.com/aizatrosli/exilegen/blob/main/exilegen/scoring/floors.py)):

- EHP ≥ 15.8k;
- lowest max hit ≥ 4.4k;
- chaos resistance ≥ 0 as a hard floor, with 30 only as a target;
- at least one mitigation layer, as a target only.

On chaos resistance and layering, they are looser than what guides now ask for.

Early hotfixes are likely and predictable. In 0.x, GGG fixed currency exploits out of cycle within days, nerfed near-immortal or bot-friendly loops mid-league (Flicker Strike charge cap, Cast-on-Freeze loops) and reverted unintended buffs, while ordinary "strong build" balance waited for the next patch **[0.5 older baseline]** ([comicbook.com](https://comicbook.com/gaming/news/path-of-exile-poe-2-update-patch-notes-cast-on-freeze); [Maxroll 0.5.0b](https://maxroll.gg/poe2/news/patch-notes-for-0-5-0b)). Any trigger loop our engine finds that looks like near-immortality carries real nerf risk in week one.

## Our engine already encodes the patch but not the creators' priorities

The engine's 1.0 work so far is patch-driven. It removed 49 gems, recorded 33 gem renames and 5 unique renames, dropped removed ascendancy nodes, capped the Energy threshold, and set `graph_token_weights` from damped patch-note ratios (Bleeding 1.6, Poisoned 1.3, Frozen 1.25, Exposed 1.2, crit 0.7, charges 0.8, volatility 0) ([repo game_1_0.json](https://github.com/aizatrosli/exilegen/blob/main/exilegen/data/game_1_0.json)). That already matches the creators on the fallers: crit, Cast on Critical, Infernalist Grinning Immolation and volatility.

The creator evidence exposes five divergences:

1. **Poison outranks bleed among creators.** Our weights put bleed first, but creator picks back poison and give bleed no 1.0 starter at all. The poison side: Maxroll updated both poison Pathfinders first, KevlarPeterson runs poison Acolyte, Moxsy runs poison impale, and the Lich builds use Contagion/Decay. On the bleed side, Bleed Rake Amazon was D tier in 0.5.5.
2. **Our supports differ from what players use.** Our support choices match the ladder's top supports with a median Jaccard of only **0.11**. We never pick Magnified Area, Prolonged Duration or Projectile Acceleration, which are the same generic staples creators keep using ([internal next-improvements](file:///mnt/project-files/research/next-improvements.md)).
3. **Our scoring favours bosses while creators weigh clear and gear-independence.** Our score is the minimum across the `pinnacle_v1` and `mapping_v1` profiles, and the pinnacle profile is usually the lower one. Creators weight clear speed and gear-independence heavily, and Gamemeca's stated principle is a "skill-performance floor" ([Gamemeca](https://www.gamemeca.com/en/view.php?gid=1785187)).
4. **We have no budget or progression axis.** The engine has no budget tier, no league-start versus min-max split, and a dead cost axis. Creator guides all follow a four-stage campaign → early maps → endgame → min-max structure.
5. **About half of the creator meta cannot be built yet.** That includes Duelist, Shadow, Demon Magus, Galvanic Rounds under its new values, and every new support and unique. PoB still runs 0.5 data, and our own rule says "Treat every PoB number as a 0.5 number" ([internal patch-1.0 note](file:///mnt/project-files/corpus/poe2/patch-1.0/patch-1.0.md)).

## Twelve prioritised changes mapped to engine hooks

The priorities run in three bands. P0 changes are cheap data edits worth making before launch day. P1 changes should land with or just after the PoB 1.0 data update. P2 changes wait for ladder evidence. Every item is a prior, weight or flag, not a verified result, and builds seeded from creator input should be tagged "pre-1.0 unverified" exactly as `builder_flags` already does.

| # | Priority | Engine hook | Change | Evidence |
|---|---|---|---|---|
| 1 | P0 | Support prior (support-beam seed) | Seed the beam per skill with creator supports plus 0.5 ladder staples (Magnified Area II, Prolonged Duration II, Efficiency II, Concentrated Area, Elemental Armament, Innervate, Ice Bite, Rage, Ancestral Call) as a prior, not a lock. Map the old elemental penetration supports to the merged Elemental Penetration. | Jaccard 0.11 gap; recurring creator links [1.0 pre-launch creator prediction] |
| 2 | P0 | `builder_rules.graph_token_weights` | Poisoned 1.3 → ~1.5, Exposed 1.2 → ~1.3, Frozen 1.25 → ~1.3. Hold Bleeding at 1.6 but mark it patch-only until the ladder confirms it. Add tokens for Decay, NecroticPoison, FlaskCharges/Concoction, Block/ShieldWall, Parry, Darkness and AmmoDetonation. Leave crit at 0.7. | Patch ratios [1.0 patch-notes fact] plus creator consensus [1.0 pre-launch creator prediction] |
| 3 | P0 | `builder_flags` | Add flags for: Whirling Assault area per level; Ice Shot shard count; Gemling Advanced Gemology; Sorcery Ward above 5,000; Spark hit rate below 1 s; tamed-beast spell damage; Hollow Form power charges; staff spell levels above +4; Forced Outcome; removed crit supports (Pinpoint Critical, Inexorable Critical) if not already in `removed.json`. | [1.0 patch-notes fact] |
| 4 | P0 | Idea sources (fifth bandit arm, `creator_meta`) | Add about 12 seed skeletons from the table above. Only the ones buildable on 0.5 classes enter today: Shield Wall Warbringer/Smith, Lightning Arrow Deadeye, poison/Concoction Pathfinder, Whirling Assault Martial Artist/Invoker, Infernalist hounds, Contagion Lich, Chronomancer freeze. Give the arm an equal, not dominant, prior, and use it as a mutation parent and reference anchor, because `corpus_prior` already "mostly re-finds the meta". | [1.0 pre-launch creator prediction]; corpus_prior lowest verified share [0.5 older baseline] |
| 5 | P0 | `floors.py` 1.0 preset (`FLOORS_1_0`) | Keep ele res 75 hard (from gear). Add an over-cap target of +10–30 for Exposure −30%. Raise the chaos res target 30 → 60, keeping 0 as the hard floor. Make a CI build infeasible below ~5k ES. Move the mitigation target from ≥1 to ≥2 layers. Add a deflection target for evasion builds. Credit Sorcery Ward at most 5,000. Keep the 0.5 EHP and max-hit p25 values, labelled provisional. | Maxroll Defence [1.0 patch-notes fact / guide rule] |
| 6 | P1 | Objective weights per config (`Scorer(weights=...)`) | Add a `league_start` weight set: EHP 0.3 → 0.4, AoE on mapping 0.3 → 0.5, and a new gear-sensitivity term rewarding a small DPS gap between template ranges 0.4 and 0.9. Keep the existing weights as `endgame`. | Low risk vs medium risk ratings; "skill-performance floor" [1.0 pre-launch creator prediction] |
| 7 | P1 | `profiles.json` | Confirm player Power 5 → 1 is applied. Credit Freeze/Pin multi-consume (1/1/2/3) per enemy rarity. Make Exposure −30% the default when the build applies it. Review Rage-at-max for Martial Artist after the Hollow Form change. Keep charges off, since max-charge nodes are gone. | [1.0 patch-notes fact] |
| 8 | P1 | Constraint presets (Scenario YAML C2) | Ship `league_starter` (forbid chase uniques such as Mageblood and Headhunter, gear range 0.4, LENIENT floors), `ssf`, `no_uniques` and `endgame` presets. | "No uniques required" starters [1.0 pre-launch creator prediction] |
| 9 | P1 | Budget tiers (`gear_templates.json`, C5 axis) | Treat 0.4/0.6/0.9 as league-start, mid and min-max tiers. Make budget a MAP-Elites axis to revive the dead cost axis. | Four-stage creator progression |
| 10 | P1 | Gear template rules (not numbers) | Require movement speed on boots. Fill runes and soul cores with resistance until capped, then max-pool or chaos resistance. Treat caster prefixes as "more". Add 6 charm slots. Value jewel sockets behind notables in tree pathing. Follow the Spirit order: core persistent skill → offensive aura → defensive buff → leftovers. | [1.0 patch-notes fact]; Maxroll guide rules |
| 11 | P1 | Ascendancy node lists and condition registry | Add Overwhelming Toxicity, Sustainable Practices 60%, Living Weapon, Wooden Wall 30%, Loyal Pack, Vassal of K'Tash, Dominion of Blood and Unbound Avatar 50%. Registry entries for Nightguard, Decay, Necrotic Poison, Contagion single-enemy spread and Parry. | [1.0 patch-notes fact] |
| 12 | P2 | Validation target | When PoB 1.0 lands, import creator PoBs as a reference set scored under both profiles. Use them, rather than ladder medians, to find which layer (tree, gear, supports) explains our 0.17–0.25× DPS gap. | Our 0.5 ladder ratio [0.5 older baseline] |

The most important P0 item is the support prior. It attacks a measured weakness rather than a guess, and creator gem lists are the most reliable creator data we have. Token reweighting comes second: it is a two-line change, and poison, freeze and Exposure are where patch facts and creator picks agree.

The creator-meta arm is deliberately ranked below both, for two reasons. Re-finding the meta is not where the engine adds value. Its best 0.5 finds came from the mechanics graph and from build-around uniques at 0.03% ladder share, not from priors ([internal methodology](file:///mnt/project-files/builder/meta-builder-methodology.md)). And half of the creator meta is unbuildable until PoB updates.

One thing to avoid: do not hand-patch numeric values such as Galvanic's 30–190% into skill data. PoB will ship those values, and our own rule forbids it.

## Re-run plan, 14 December to 1 January

| When | What to collect | Engine action |
|---|---|---|
| T+3–5 days (14–16 Dec) | Check whether the PoB-PoE2 1.0 tree and gem data has shipped. Pull the first poe.ninja 1.0 ascendancy and skill shares, moving to GGG's OAuth ladder API for compliance. Read hotfix notes. | If PoB 1.0 has shipped, run the patch to-do list (pob-redux bump, `trees/poe2/1_0`, `gen_conditions.py`). Score how the creator predictions held up: share of each predicted archetype, and whether the disputed ones (Supporting Fire, Totem Oracle, Disciple of Varashta, Contagion Lich) landed. |
| T+7–10 days (18–21 Dec) | Full 1.0 corpus re-collection: shares, supports per skill, keystones, uniques, PoB defence percentiles. Pull the top-1,000 ladder and poe.ninja overall separately. | Rebuild `corpus.json` and `ladder_ref.json`. Replace the creator support prior with ladder top-5 per skill. Recompute floors p10/p25/p50 into `FLOORS_1_0`. Refit `graph_token_weights` from ladder mechanic shares. |
| T+14–21 days (25 Dec–1 Jan) | Second snapshot for trends. Ranked lists of rising and falling builds. Exploit and nerf list. | Re-run the `one_button` and open runs against the 0.5 archive. A/B the creator arm against the other arms on verified-build rate. Retire creator priors that the ladder contradicts. Promote anti-meta cells whose ladder share is low and whose scores are high. |

## Conclusion

The pre-launch creator meta mostly confirms what the patch notes already told the engine: crit and Cast on Critical fall, ailments and buffed base skills rise. The creator evidence adds three things the patch notes did not. First, **poison, not bleed, is where creators actually build**, and **defence built into the skill or ascendancy is what they call "safe"**, which is a different ranking from our current token weights and our single-layer floor. Second, our weakest component, support selection, is exactly where creators and players agree with each other and disagree with us, which makes a generic-staples prior a cheap, high-confidence fix. Third, creator and ladder popularity are shaped by league-start economics and clear speed. Our engine has no budget or progression dimension, so it will keep diverging from "the meta" for structural reasons, not just because of PoB gaps.

The practical stance for launch week is to use creator picks to calibrate priors, floors and flags. They should not become the source of builds. Treat any surprising engine result on a new-class or unbuildable skill as unverified until PoB 1.0 data lands, and let the T+7–10 ladder snapshot overwrite every creator-derived number in this plan.
