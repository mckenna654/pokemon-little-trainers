# Testing

Compiling is not testing. Each result below says **how** it was verified:
- **Emulator (automated)**: the compiled ROM was played by script in a headless mGBA core and the
  game's memory was checked.
- **Emulator (automated, screen)**: the same, but the test reads what is drawn: the pixels of the
  screen, or a sprite's picture as the console holds it.
- **Screen tour**: every sheet of `python3 -m tests.emu.screen_tour` examined tile by tile.
- **Manual**: a person played it. **Source review**: read only. **Compiled**: builds, nothing more.

## How to run
```bash
scripts/test.sh          # everything except the whole-game run
scripts/test.sh quick    # hygiene + unit tests (no ROM needed)
scripts/test.sh full     # everything, plus the whole game played by following the arrow (several minutes)
python3 -m unittest tests.emu.emu_story -v     # one emulator test file
```
Screenshots from emulator tests land in `builds/screenshots/` (local only).

**Looking at the screens** is a separate step from the tests: `python3 -m tests.emu.screen_tour`
plays through the screens a child sees and writes contact sheets to `builds/screenshots/tour/` for
a reviewer to inspect one by one. The procedure is the `playtest` skill
(`.claude/skills/playtest/SKILL.md`).

## How the emulator tests work
- `scripts/build-emu.sh` builds mGBA 0.10.5's core from source and `tools/gbarun.c` on top of it.
- Tests press real buttons. Nothing is patched into the ROM for testing, and no cheats are used.
- The ROM is deterministic under scripted input, so a test either always passes or always fails.
- `tests/emu/checkpoints.py` caches save states per ROM build in `work/emu-cache/` to skip replaying
  the intro; a new build invalidates the cache automatically.
- Speed: roughly 2,000 game frames per second (about 30× real time) on an M-series Mac.

## Results log
### 2026-12-07 — Catch-up aims at the next gym leader (patch 0064)
- **New, emulator (automated):** catch-up aims at Brock's Onix (14) with no badges and at Misty's Starmie (21)
  after the first badge; both **failed first**. Older catch-up tests now set the starter above Brock's level
  where they check the six-strongest average; the experience tests in `emu_modes` and `emu_milestone1` use the
  higher of the two targets.
- **Random choices** (`qa_journey.py --play random`): Junior/Charmander 4, 0 and 4 badges (75/0, 7/8, 76/2;
  before this change 1, 0, 1); Junior/Squirtle 4 badges (77/0); the 4-badge runs stopped at the Rocket Hideout
  spinning-floor maze. Little/Charmander 8 badges, 138 won / 2 lost, stopped at Agatha.
- Suite and clean build: see the release run below in `PROGRESS.md`.

### 2026-12-07 — Grouped PC, bosses face your best six (patches 0057–0063)
ROM SHA-1 `f2d91e34fe2147bac6845a5d4c873d99db8a9cff`. Headless mGBA only.
- `scripts/test.sh`: hygiene OK, 55 unit tests and 147 emulator tests pass, 1 skipped.
- **New, emulator (automated), `emu_random_team.py` (30 tests):** the PC puts one of each kind first in Pokédex
  order with the best PC copy, spares after, eggs last, packed from box 1; nothing lost; Classic's PC untouched;
  " ×3" in the PC's info text (Classic: none); bosses face the six highest-level kinds; a level tie goes to a kind
  not weak to the boss; only the Pokémon a shortened boss team sends out count (Agatha on Little); the lead
  suits the fight and weak kinds go last; a team still fills when most kinds are weak. Each new behaviour test
  **failed first** on the build before its change.
- **Looked at:** the PC with "Lv20 ×2" and "Lv30 ×3" (`builds/screenshots/pc-grouped*.png`): the text fits.
- **Random choices on Junior** (`qa_journey.py --play random`, three player seeds): with random boss teams that
  avoid weak kinds, Charmander got 0, 0 and 1 badges; with bosses facing the best six, 1, 0 and 1 (stuck at Brock
  or Misty, team levels 4–13 at Brock). Squirtle 3 and 4 badges (Route 10, Rocket Hideout maze; 2 lost). The
  boss changes did not fix the Charmander stall: see `KNOWN_ISSUES.md`.
- **Little, same build:** whole game by arrow and A reached the Hall of Fame (`LT_FULL_RUN=1`, 655 s); random
  choices with Charmander got all 8 badges (138 won / 4 lost) and reached the Elite Four.
- **Review:** a fresh reviewer read the PC and boss changes: arranging cannot lose or duplicate a Pokémon; the
  text cannot overflow. Fixed: the boss's types counted Pokémon a shortened team never sends. Deferred: a full
  PC may pause up to about a second when switched on; the count is cut at level 100 with 10+ copies.

### 2026-12-06 — Random battle teams, catch-up experience, Fly with the HM (patches 0052–0056)
ROM SHA-1 `1c57722ba916236d34f066b96e093cdbd2592e30` (the long runs below used `a5dec6e4…`, the same build
before patch 0056, which only changes the Fly entry in the party menu). Headless mGBA 0.10.5 only.
- `scripts/test.sh`: hygiene OK, 55 unit tests and 136 emulator tests pass, 1 skipped (the whole-game run, done
  separately below).
- **New, emulator (automated):** `emu_random_team.py`, 19 tests. Draw from the PC, one of each kind at its best
  copy, nothing lost over five battles with 30 Pokémon, bosses always get the strongest (8 reseeded draws, and a
  control showing ordinary battles leave it out), eggs and mail stay, a one-Pokémon collection, a double battle
  with one kind, a full PC with a stronger PC copy, Classic unchanged; catch-up amounts, the six-strongest target,
  the ceiling, Junior and Classic; Fly with the HM, Classic needs the move, a lead with four field moves keeps
  CANCEL. The behaviour tests **fail on the build before** (catch-up, draw from the PC, best copy, bosses, Fly,
  the Fly-menu overflow).
- Older tests changed where they assumed a fixed party or duplicate kinds (`emu_playtest1`, `emu_qa_flows`,
  `emu_modes`, `emu_milestone1`); the damage tests in `emu_types` now skip turns where the foe was burnt (a burnt
  Rattata's Guts made the test depend on the random seed).
- **Whole game by arrow and A on Little:** Hall of Fame (`LT_FULL_RUN=1`, 925 s).
- **Whole game by random choices** (`qa_journey.py --play random`, normal ROM, Junior's original puzzles on):
  Little/Charmander 8 badges, 147 won / 11 lost, stopped at the Elite Four. Junior/Bulbasaur and Junior/Squirtle
  4 badges each (68/8 and 70/7), both stopped in the Rocket Hideout spin-tile maze, a puzzle Junior keeps (the
  2026-12-04 runs had the puzzles off). **Junior/Charmander 1 badge: lost to Misty eleven times running**
  (19 won / 17 lost, team levels 13–20, draws that included Geodude and Rattata), stopped after an hour of play.
- **Looked at:** a wild battle with a drawn team (Caterpie leading), the party screen after it, Brock facing a
  team with the strongest (Zapdos) in it, FLY on the lead's menu and the fly map (`builds/screenshots/rt-*.png`,
  `fly-*.png`).
- **Review:** a fresh reviewer read the whole change: no path loses or duplicates a Pokémon. Fixed: the Fly
  entry could overflow a full action list; the boss test could pass by chance. Deferred: a one-kind collection
  keeps one fighter, so double-battle trainers refuse (as with one Pokémon in the original); a mail holder can
  share its kind with a drawn Pokémon; the draw reads each PC Pokémon several times (a possible short pause
  before battles with a big PC, not measured).
- **Not tested:** play by a person; real devices; the grouped PC (not built yet).

### 2026-12-04 — Harder Junior and Little, breakable balls on Junior (patches 0049–0051)
ROM SHA-1 `f70cf14504a9ebc469cc351342aa137a16646007`. Headless mGBA 0.10.5 only.
- `scripts/test.sh full`: hygiene OK, 55 unit tests and 117 emulator tests pass, none skipped
  (whole game on Little Trainer by arrow and A included).
- **New, emulator (automated):** `emu_modes.py`: Junior damage (110%/90%, gentler types), opponents'
  critical hits, experience, team sizes, balls that break, the message and the number left, CATCH
  hidden with none left and a new ball next battle; Little has none of these. Seven of the
  ten **fail on dev.7**; the boss-team test and the two Little checks pass there too.
- **Whole game by random choices** (`qa_journey.py --play random`: any shown battle button except RUN),
  Junior numbers on a test-only copy with the puzzles and the Sevii Islands trip off:
  all three starters got eight badges; none finished (Route 22 rival for Bulbasaur, Elite Four for the
  others), stopping after an hour with nothing new. Before patch 0051 (100%/100% damage, bosses of
  six, bench share 25%) they got 8 (Squirtle), 4 (Bulbasaur) and 1 (Charmander) badges.
- **Whole game by A alone:** Little finished with all three starters (0, 0 and 3 battles lost), on the
  build before 0051, whose Little numbers are the same. With the numbers before 0051 and A alone, Junior (puzzle-free)
  finished with Charmander only.
- **Screens:** all 26 sheets (309 tiles) of the screen tour and the four ball pictures were opened by a
  fresh reviewer: no new defects. Few Junior screens are in the tour.
- **Not tested:** Junior's original puzzles; whether thoughtful play beats the bosses on Junior; Junior's
  exact catch odds (only the Little odds are measured); play by a person; real devices.

### 2026-11-26 — Junior Trainer uses Little Trainer's menus (patch 0048)
ROM SHA-1 `96e8235eafeb99425d2a0bc51e8970c16bfb4900`.
- `scripts/test.sh`: hygiene OK, 55 unit tests and 107 emulator tests pass (1 skipped, as before).
  The whole-game run (`scripts/test.sh full`) was not repeated: it plays on Little Trainer, which
  this change does not touch.
- **New, emulator (automated):** `emu_milestone2.JuniorPictureMenu` (Junior: ATTACK is one press,
  no move list or bag; the last PP of Scratch is spent; with no PP left ATTACK borrows Tackle; the
  real moves are unchanged after the battle) and `emu_menus` Junior test (no move list after
  ATTACK). Both **fail on the dev.6 code** and pass on this build.
- **Looked at:** the Junior wild-battle screen shows the four picture buttons with the ring on the
  suggested attack (`builds/screenshots/menu-junior-picture-menu.png`).
- Not tested on Junior: a whole play-through, the nickname and move-learning screens (the same
  switches as Little Trainer, which are tested there). Not played by hand.

### 2026-11-26 — QA fixes (patches 0039–0043, v0.1.0-dev.4)

Build: ROM SHA-1 `ec6579987f7a43ff665e84a5eafc8d85d4d5376f`. Headless mGBA 0.10.5 only.

| Check | Result |
| --- | --- |
| Each fix's test on the QA build (`7d7e33b7…`) and on the fixed build | Fails on the QA build (7 tests; the Berry Pouch test on the build before patch 0043), passes on the fixed build |
| `tests/emu/emu_qa_flows.py` | 19 tests pass (toss, Berry Pouch, Classic keeps TOSS, release, evolution, full party, full PC, Arena Trap run, trapped and ability-trapped CHANGE, CHANGE back when free, double-battle CHANGE and its control, tick and cross colours on the PC's and TM Case's Yes/No, ghost battle, saving, modes) |
| `tests/emu/emu_types.py` | 5 tests pass: Little Trainer's gentler type matchups measured as exact damage both ways (resisted ½ → ¾, super effective 2× → 1.5×, double resistance ¼ → ⅜, mixed and the other direction unchanged), the suggested attack following them, and Classic unchanged. The softened cases and the suggestion fail on v0.1.0-dev.5 |
| `scripts/test.sh full` on the final build | 55 unit tests; 97 emulator tests, none skipped (the whole game by arrow and A included): pass |
| Screen tour of the final build against the QA tour | 319 of 319 screens identical: the fixes change nothing on the tour's screens |
| Changed screens looked at | Bag item menu (USE, GIVE, CANCEL); PC menu (STORE, SUMMARY, MARK, CANCEL); trapped battle (no CHANGE); Marowak and full-PC battles (no CATCH) |
| Code review of the patches | One gap found (Berry Pouch TOSS), fixed in 0043; one double-battle case filed as #8 |

**Not tested:** play by a person or a child; other emulators and devices; a whole game on Junior or
Classic; a double battle with CHANGE (#8).

### 2026-11-26 — QA play-through and accessibility review (no gameplay changes)

Full report with every finding, reproduction steps and evidence: **`docs/QA-2026-11-26.md`**.
Build: `develop` `9c8cf67`, ROM SHA-1 `7d7e33b779032bddfe3cdcaceb6a9c3b96b18314` (rebuilt from
clean; same as the released `v0.1.0-dev.3`). Headless mGBA 0.10.5 only.

| Check | Result |
| --- | --- |
| `scripts/build.sh clean`, then `scripts/test.sh full` before any QA change | 49 unit, 82 emulator tests including the whole game: pass |
| Whole game, fresh save, arrow and A only, no memory edits (`tests/emu/qa_journey.py`) | Squirtle 207 min, Charmander 211 min (lost to Misty twice), Bulbasaur 270 min (lost to the Silph rival twice and the Champion twice): **all reached the Hall of Fame** |
| Wander off the arrow / walk back along it / mash every button (`tests/emu/qa_property.py`, 10 states × 2 seeds) | 60 of 60 pass; no Pokémon lost while mashing (items used: 0 in every run, recorded, not a pass condition) |
| Arrow pictures, all 8 directions | Clean; one flag traced to a harness bug (QA-10, fixed) |
| Flows off the route (`tests/emu/emu_qa_flows.py`, new in the regular suite) | 8 pass; 4 expected failures are open bugs QA-01 to QA-04 (issues #3–#6), each counted only when its bug check fails (`known_bug`, unit-tested in `tests/test_known_bug.py`) |
| Screens | 2,254 journey and tour screens on 190 sheets, reviewed by 5 independent reviewers; every finding checked by Claude, false alarms listed in the report |
| Regular suite after adding the QA tests and the harness fix (`scripts/test.sh`, before the review fixes) | 49 unit tests; 94 emulator tests, 1 skipped (the opt-in whole game), 4 expected failures (bugs #3–#6): pass |
| Full suite after the code-review fixes (`scripts/test.sh full`) | 55 unit tests; 94 emulator tests with none skipped (the whole game by arrow and A played again on the fixed harness and passed), 4 expected failures (bugs #3–#6): pass |

**Not tested:** play by a person or a child; other emulators and devices; a whole game on Junior
or Classic; the Game Corner, Power Plant, Seafoam and the legendary birds; the Sevii Islands.

### 2026-11-26 — README copy and structure

Documentation-only update. Checked all 28 README local links, images and section anchors, balanced
code fences and the collapsible Steam Deck instructions; `git diff --check` passed. No game,
artwork or tool changes; no ROM compilation or emulator tests were run for this edit.

### 2026-11-25 — Steam Deck installer (`steamdeck/install-little-trainers.py`)

**Not run on a Steam Deck or on any Linux machine.** Everything below was on macOS.

| Check | Method | Result |
| --- | --- | --- |
| Install, update, check, repair, patch file from disk, ROM inside a zip | `tests/test_steamdeck.py` on made-up ROMs in temporary folders, with the download replaced | Pass |
| Wrong ROMs are refused and named (v1.0, LeafGreen, a changed copy, wrong size); the original is never overwritten | Same | Pass |
| The patch format: a project-made patch applies; a damaged one or one for another ROM is refused | Same | Pass |
| The pop-up-window path | Same, with a stand-in program in place of zenity that records what it is asked and answers from a list. **The real zenity was not run** | Pass |
| The real thing, signed out | With Jake's FireRed v1.1 and the public release: `--check` reports "not installed, newest v0.1.0-dev.3"; install produces SHA-1 `7d7e33b7…` (the released build); running again does nothing | Pass |
| The real update | Installed `v0.1.0-dev.2` from its patch file, then ran with no options: offered and made the update to `v0.1.0-dev.3`, SHA-1 `7d7e33b7…`; the original ROM's checksum unchanged | Pass |

Not tested: SteamOS itself, the real zenity windows, EmuDeck/RetroDECK folder detection on a real
Deck (the folder names come from those projects' usual layouts), SD-card paths, and whether a
save from one test build really carries on in the next.

### 2026-11-25 — Easier-not-certain rules, diagonal arrow, white flash (patches 0035–0038)

Build: ROM SHA-1 `7d7e33b779032bddfe3cdcaceb6a9c3b96b18314`. Emulator: headless mGBA 0.10.5 only.

| Check | Method | Result |
| --- | --- | --- |
| Common Pokémon are caught nearly every time | `emu_catch.py`: 20 balls at a healthy Route 1 Pokémon, each from the same saved moment a few frames later (so each gets different luck); at least 19 must catch | Pass |
| A rare Pokémon usually breaks free; weakening helps | Same method with an Onix made to appear: 40 balls at full health must catch between 3 and 26 times (the game's sum gives 34%); 20 balls at 1 HP must catch at least 19 | Pass |
| A miss costs nothing | After a miss the buttons are back, the Onix is there with the same health, the party is unchanged, and throwing again (bag still empty) catches it | Pass |
| Classic keeps the original odds | 40 Poké Balls from the bag at a healthy Route 1 Pokémon on Classic: between 3 and 26 catches (the original sum gives 34%) | Pass |
| Damage taken 50%, bosses bring three | `emu_milestone1.py` (damage compared with every value the formula allows at 50%; at these low levels the 50% and 60% ranges overlap, so this is a weak check), `emu_world.py` (Lorelei brings 3, keeps Lapras) | Pass |
| Either direction of a diagonal arrow is a good step | `emu_diagonal.py`: Route 1 to Viridian City twice, once taking the path's own step and once taking the arrow's other direction whenever it is diagonal. Neither walk bumps into anything; the second is no more than four steps longer; at least three diagonals are seen | Pass |
| The diagonal arrow is one whole arrow | Read from the console's sprite memory: mirror-symmetric about its diagonal, comes to a point, head in the half it points to, tail much narrower | Pass |
| The box never shows a half-drawn menu | `emu_playtest1.py`: every frame of a turn is looked at; **failed before the fix** (all 120 sample points blanked for six frames) | Pass |
| Regular suite | `scripts/test.sh`: 34 unit tests, 82 emulator tests (1 skipped: the opt-in whole-game run) | Pass |
| Whole game by arrow and A | `LT_FULL_RUN=1 python3 -m unittest tests.emu.emu_full_game` on this build: 8 badges, Hall of Fame at 206 minutes of play. (Also passed on the build before the flash fix, at 212 minutes.) | Pass |
| CI and release build | GitHub on `main` at `1b30874` (run 45561805585): baseline, build, unit and emulator tests, whole-game play-through. `scripts/release.sh` locally: clean rebuild gives the same ROM; the published patch applied to the original ROM gives SHA-1 `7d7e33b7…` | Pass |
| Screens | Screen tour (319 screens, 27 sheets) with new scenes: a diagonal arrow, a hard-to-catch Pokémon with misses. An independent reviewer examined all 26 sheets of the tour taken before the flash fix | Found the white flash and a tour scene that no longer showed a beaten Pokémon (both fixed); other points below |

The reviewer's other points: confetti can cover the arrow for a moment (known issue); the up
arrow sat further from the player than the others (fixed, patch 0038); CHANGE and the attack
burst are hard to name (known); the save box and level-up banner are original FireRed layouts.
After the fixes the tour was retaken and the changed scenes (the forced beaten Pokémon and party
screen, the arrows) were looked at again by Claude; the full set of sheets was not re-reviewed
independently after the last two patches.

**Not tested:** play by a person or a child; any other emulator or device; arrows pointing left,
down-left and down-right on a screen (flips of pictures that were seen); diagonal arrows in caves,
on water or indoors; catching legendaries; the Safari Zone's own catching screens beyond what the
whole-game run passes through.

### 2026-11-25 — Illustrated artwork integrated (patch 0034)

Build: ROM SHA-1 `3074c0e690ce1502423ca873a24029f83a984d7f`. Emulator: headless mGBA 0.10.5 only.

| Check | Method | Result |
| --- | --- | --- |
| The game contains the pack's three pictures and none of the old drawings | `tests/emu/emu_art.py` (looks for each picture's bytes in the ROM); failed before the change | Pass |
| Nothing else in the ROM changed | Byte comparison with the previous build (rebuilt from its patch): 4,416 bytes differ, all inside the battle buttons, Start menu pictures and title plaque | Pass |
| Title letters are separate; plaque is solid | `tests/test_art.py`; the letter test failed on the first export (LITTLE came out as four shapes) | Pass |
| The bag is a green bag | `tests/test_art.py`; failed on the first export (13 green pixels, 85 grey) | Pass |
| Pictures fit the game's limits (sizes, menu rows, ring colour, palettes), generator copies the pack | `tests/test_art.py` | Pass |
| Regular suite | `scripts/test.sh`: 32 unit tests (34 after two colour-matching tests were added), 75 emulator tests (1 skipped: the opt-in whole-game run) | Pass |
| Screens, old build against new | Screen tour of each (216 screens each, checkpoints warm): 197 identical; 19 differ, every differing pixel inside the title plaque, the battle button row or the Start menu picture column | Pass |
| Changed screens looked at | Title, wild battle menu, trainer battle menu (with CHANGE), Start menu, enlarged, by Claude; all 21 buttons and 9 menu pictures as enlarged previews | No defects seen; doubts in `docs/KNOWN_ISSUES.md` |
| Independent look at every sheet | A reviewer with no knowledge of the change examined all 19 sheets of the **first export** | Found the title ("UTTLE TRAINERS", stray pixels) and the bag (unnameable); both fixed by re-exporting. Its other points were present before the change (see below) |
| Whole game by arrow and A | Not repeated locally: no code changed. GitHub ran it on `main` at `c18e329` (run 45528579646) | Pass (CI) |
| Release build | `scripts/release.sh`: clean rebuild, then the suite again (34 unit tests, 75 emulator tests, 1 skipped). Same ROM and patch hashes as the build tested above; the published patch applied to the original ROM gives SHA-1 `3074c0e6…` | Pass |

The reviewer's other points, each checked against the old build's tour, where the same pixels
appear: hearts jumping in the forced leader fight (the tour writes HP to memory, as its labels
say); the player's pixels at the edge of the save box; the small suggested-attack mark that reads
as a dot; uneven confetti pieces; the player's name differing between the tour's first part and
the rest (two separate runs). They are recorded in `docs/KNOWN_ISSUES.md` where they matter.

A lesson for comparing tours: the first comparison showed whole battles differing, which was not
the artwork. A tour that has to create its checkpoints plays out differently from one that loads
them. Compare tours taken the same way (see the playtest skill).

**Not tested:** play by a person or a child; any other emulator or device; 16 of the type
symbols and the Pokédex and card pictures on a compiled screen; Junior and Classic screens (they
share the same pictures; only their existing automated checks ran).

### 2026-11-25 — Codex artwork pack and source review (before integration; Codex's own record)

- All 33 existing patches replayed cleanly on pinned upstream; local `game/` remains clean.
- 23 existing unit tests passed (`python3 -m unittest discover -s tests -p 'test_*.py' -t . -v`).
- Navigation check passed: 30 goals, 25 route tables, 425 maps. Expected notes: Surge/Blaine
  routes do not solve Junior's original barriers.
- `assets/generated/build_pack.py` validated 27 transparent source PNGs and nine four-bit
  graphics sheets: dimensions, palette range, reserved ring colour, menu row spacing, solid title
  interior, per-source size limit and hashes. Six optional larger menu icons also exported.
- Visually examined: every old/new battle pair (21), every Start-menu position (nine), and the
  reduced/reassembled title plaque. Corrected a transparent hole in the title export.
- **Not performed:** new ROM compilation, baseline comparison, emulator tests, screen tour,
  whole-game play-through, audio checks or device/child play. This is an asset handoff for
  Claude to integrate and verify; earlier game results below were not rerun in this session.

### 2026-11-24 — foundation (baseline build, no gameplay patches)
| Check | Method | Result |
| --- | --- | --- |
| Original ROM is FireRed (USA, Europe) v1.1 | SHA-1, SHA-256, CRC32, header fields | Pass |
| Unmodified source rebuilds byte-identical to the original ROM | `scripts/build.sh baseline` + `cmp` | Pass |
| BPS created by Floating IPS, applied by `tools/bps.py`, SHA-256 equals compiled ROM | `scripts/build.sh` | Pass |
| Guard blocks ROMs (by name and by content), saves, states, patches, keys, history leftovers | 6 unit tests | Pass |
| BPS encoder/decoder | 8 unit tests | Pass |
| Power-on → new game → bedroom | Emulator (automated) | Pass |
| Leave house, Oak cut-scene, choose Charmander | Emulator (automated) | Pass |
| Rival battle won by pressing only A | Emulator (automated) | Pass |
| Walk to Route 1, wild battle starts | Emulator (automated) | Pass |

### 2026-11-24 — Milestone 1 rules, Little Trainer preset (patches 0001–0003)
All **Emulator (automated)**, `tests/emu/emu_milestone1.py`, starting on Route 1 with Charmander.
Control run: the same nine tests were run against unmodified FireRed
(`LT_TEST_BASELINE=1`) and the eight that existed at the time all failed there, as they should.

| Rule | What the test does | Result |
| --- | --- | --- |
| Catch with an empty bag, at full health; ball not used up | Two wild Pokémon caught in a row through BAG → POKé BALLS → USE; party grows to 3; ball count stays 1 | Pass |
| Heal after battle | Takes damage for three turns, wins; HP full and status clear afterwards | Pass |
| No PP use | PP identical after using two moves | Pass |
| Attacks never miss | Accuracy forced to −6 in RAM; every Scratch over four battles still hits | Pass |
| Damage scaling, no enemy criticals | Damage taken and dealt compared with every value the Gen 3 formula allows at 60% / 150%; ranges do not overlap the original's | Pass |
| Experience ×2.5 and bench share | Exact experience gained by the battler and by a benched Pokémon | Pass |
| Auto-learn: better attack | Full move list of status moves + Scratch; level 13 swaps Growl for Metal Claw, no prompt | Pass |
| Auto-learn: skip useless move | Level 19 Smokescreen is not learned over existing attacks | Pass |
| Losing | Faints to a wild Pokémon: no money lost, sent home, party restored | Pass |

Also checked by eye from emulator screenshots: the new "is tired!" / "need a little rest!" text
fits its boxes.

### 2026-11-24 — Simple battle menu (patch 0004)
All **Emulator (automated)**, `tests/emu/emu_milestone2.py`. The Milestone 1 tests were rewritten
to play through the new menu and still pass.

| Check | Result |
| --- | --- |
| ATTACK is one press, never opens the move list, uses the basic move (Scratch) | Pass |
| SPECIAL uses the Pokémon's own-type move (Ember) | Pass |
| With one attack only, both buttons use it | Pass |
| A Pokémon with only Growl and Leer borrows Tackle; its real moves are unchanged afterwards | Pass |
| CATCH is one press with an empty bag, at full health, twice in a row; the bag never opens | Pass |
| RUN works three times in a row with speed forced to 1 | Pass |
| Pressing B ten times in the menu does nothing | Pass |
| Menu shows the four actions (screenshot checked by eye; later replaced by pictures) | Pass |

### 2026-11-25 — Picture menu, hearts and remaining rules (patches 0005–0008)
All **Emulator (automated)** unless marked. 30 emulator tests in total now pass.

| Check | Result |
| --- | --- |
| Picture menu appears; ring moves with LEFT/RIGHT and stops at both ends; UP/DOWN/B do nothing | Pass |
| Cursor starts on the recommended attack (Ember over Scratch), then stays where the player left it | Pass |
| With one attack only, the cursor starts on the first button | Pass |
| Opponent turned into a Ghost in RAM: Scratch is not offered, a typeless attack is borrowed, it does damage, and there is no recoil | Pass |
| First rival battle uses the picture menu in trainer layout (ATTACK, SPECIAL, CHANGE; no RUN) and is won by pressing A | Pass |
| Opponent that only knows Thunder Wave: the player's Pokémon is never paralysed over four turns | Pass |
| Benched Pokémon evolves (Caterpie → Metapod) while the test taps B throughout: evolution is not cancelled, Harden is skipped with no question, moves unchanged | Pass |
| Buttons, ring, recommended star, label text, hearts (full / half / empty) | Screenshots checked by eye |
| Wild encounter rate halved | Source review only |
| Start menu opens with pictures, has no trainer card entry, closes with EXIT and with B | Pass |
| SAVE from the new Start menu, then power cycle and CONTINUE: same map, position, Pokémon, level and money | Pass |
| Start menu and save dialog drawn cleanly | Screenshots checked by eye |

Patches containing the new art were re-applied from scratch and rebuilt to the identical ROM.

### 2026-11-25 — Navigation, HM-free moves, team caps, simple puzzles (patches 0011–0016)
All **Emulator (automated)**. 48 emulator tests in total.

| Check | Result |
| --- | --- |
| **Arrow-only play-through:** a test player that only walks where the arrow points, presses A when there is no arrow or something is in the way, and presses ATTACK in battle goes from a new game to the Boulder Badge (starter, rival, parcel, Pokédex, Viridian Forest, Brock) | Pass (about 43 minutes of game time, 63 s to run) |
| Story goals file is consistent with the maps: all 28 goals reachable in order | Pass (`gen_nav.py --check`) |
| At every goal from Misty to the Pokémon League, with the story state recreated by script, the game picks that goal and shows an arrow | Pass |
| Ordinary trainer with three Pokémon brings two; Lt. Surge brings two with no badges and three with three; Lorelei brings four including Lapras | Pass |
| Cut a tree and Surf with a Charmander that knows neither move, once the HM and badge are held; refused before | Pass |
| Rock Tunnel is lit | Pass |
| Kadabra evolves into Alakazam at level 36 with no trade | Pass |
| Lift in the Rocket Hideout opens on B4F when Giovanni is the goal, with no floor menu | Pass |
| Spin tile does not carry the player away | Pass |
| Lt. Surge's gates are open and the arrow leads to him | Pass |
| Victory Road's first rock barrier is walkable | Pass |

### 2026-11-25 — Autosave, presets, banner, colours, long arrow-only run (patches 0017–0019)
| Check | Method | Result |
| --- | --- | --- |
| OPTION → MODE changes Little → Junior and the value is kept | Emulator (automated) | Pass |
| Classic preset shows the original FIGHT menu and move list | Emulator (automated) | Pass |
| Junior preset keeps the arrow but shows the move list | Emulator (automated) | Pass |
| Autosave fires when a goal is completed and the game carries on | Emulator (automated), as part of the arrow play-through | Pass |
| Title banner, brighter map colours, solid arrow | Screenshots checked by eye | Pass, **wrongly**: the arrow was in fact drawn from the wrong pieces and the banner was hard to read (see the playtest section below). A glance at a small screenshot is not a check |
| **The whole game by arrow** (`tests/emu/emu_full_game.py`): one continuous play from a new game, pressing only the arrow's direction and A, nothing set up behind the game's back: all eight badges, Victory Road, the Elite Four and Champion, into the Hall of Fame | Emulator (automated, opt-in: `scripts/test.sh full`) | **Pass**: Hall of Fame after 207 minutes of game time (12 minutes to run). Badges at 17, 33, 60, 88, 123, 140, 171 and 180 minutes; the starter was Lv 68 at the eighth badge |
| No typing: A alone starts a new game with real names; catching and gift Pokémon ask for no nickname | Emulator (automated) | Pass |
| Tick and cross on Yes/No boxes (pixel colours read from the window) and A still answers yes | Emulator (automated) | Pass |
| Trainers never ask about switching; a beaten Pokémon is replaced by pressing A | Emulator (automated) | Pass |
| Rare Candy teaches the new move without the "forget a move" screen | Emulator (automated) | Pass |
| Confetti appears when a badge is earned and stops by itself | Emulator (automated) | Pass |
| The arrow leads through all five League rooms (trainer first, then the door) to the credits | Emulator (automated; set-up jumps the story forward and makes the test Pokémon sturdy) | Pass |
| LeafGreen-only Bellsprout turns up beside Oddish on Route 6 (40 wild meetings) | Emulator (automated) | Pass |
| Hearts without numbers, new type symbols, shorter intro | Screenshots checked by eye | Pass |

Problems the whole-game run exposed, all fixed: ground heights ignored (Safari Zone plateaus,
where surfing can start and stop); the arrow planning without Surf while the game allowed it (an
hour lost circling the Safari Zone); a town's other areas pulling the path over a one-way ledge;
locked doors with guards (the arrow now leads to people nearby when there is no way onward);
standing on a tile that was occupied when the path was made; Blaine's quiz doors; being carried off
to the Sevii Islands by pressing A at Bill; a Strength boulder pushed into a dead end in Victory
Road (the arrow now walks around boulders); the League rooms' shut doors; a Water attack
recommended against a Lapras that absorbs water; and the party screen that could not be passed
with A after a Pokémon was beaten. Earlier ones: wrong ladders, exits covering a whole map edge,
people or items blocking corridors, people moved by scripts, and returning home after a loss.

Still not covered by automation: the Junior preset's unsimplified puzzles; optional areas; what
happens when the player wanders off the arrow's route for a long time.

GitHub Actions (Ubuntu): baseline checksum match, patch build and the regular emulator tests pass
on every push; the whole-game run is an extra step for `main`.

### 2026-11-25 — Jake's first playtest and the fixes (issue #1, patches 0027–0033)
**Manual (Jake, 2026-11-24):** `v0.1.0-dev` in mGBA 0.10.5 on Windows, from a new game into the
first rival battle. He reported: the arrow "bugged"; the same word on both attack buttons; swap
arrows on CHANGE that say nothing about Pokémon; "wrong colour in text during fight". Every one
was plainly visible in screenshots the tests had already saved, and no test had looked.

| Check | Method | Result |
| --- | --- | --- |
| Each defect reproduced on the released build before any change | Screenshots, tile-map dump, enlarged crops | Reproduced: all four, plus scraps of tiles at both ends of the picture menu and a hard-to-read title banner |
| The arrow is one whole arrow (two sides match, a point at the front, one tail), read from the sprite's tiles and flip bits, pointing up or down and sideways | Emulator (automated, screen) | Pass (failed on the old build) |
| The picture menu fills the box: both end columns are plain panel | Emulator (automated, screen) | Pass (failed on the old build) |
| One attack → one attack button; RIGHT from ATTACK lands on CATCH; two attacks → two buttons | Emulator (automated, screen) | Pass (failed on the old build) |
| When the second attack goes away mid-battle the ring returns to ATTACK and each picture stays on the button that does what it shows | Emulator (automated, screen; set-up edits the move list) | Pass |
| First rival battle, won and lost: Oak's lecture window is never written in | Emulator (automated) | Pass (failed on the old build) |
| Classic preset still gets Oak's lecture (also proves the check above looks in the right place) | Emulator (automated) | Pass |
| First rival battle with one Pokémon: ATTACK is the only button | Emulator (automated, screen) | Pass (failed before the fix) |
| First rival battle with a second Pokémon (set-up: gift by script): CHANGE then A alone sends it out, and nobody explains the party screen | Emulator (automated) | Pass (failed before the fix) |
| The Professor's "So your name is…?" box has the tick and the cross | Emulator (automated) | Pass (failed before the fix) |
| Title words sit on a solid plaque (no see-through pixels except the rounded corners) | Unit test on the generated art | Pass (failed on the old art) |
| New CHANGE picture, title plaque clear of the logo, PRESS START and Charizard | Screen tour and enlarged crops, by eye | Pass |
| A beaten wandering trainer standing north of the boardwalk corner on Route 13 (set-up: story flags by script; the battle itself is real): the arrow leads round him on foot | Emulator (automated) | Pass (failed before the fix: the arrow looped into the water and back) |
| Regular suite | `scripts/test.sh` | 23 unit tests and 72 emulator tests pass |
| The whole game by arrow, on the build with all these fixes | `scripts/test.sh full` equivalent on a copy of the ROM | **Pass** on the final build (ROM SHA-1 `1c3dbcc5…`): Hall of Fame after 206 minutes of game time; badges at 17, 34, 60, 86, 122, 140, 168 and 177 minutes. The build just before it **failed** (see below) |
| Screen tour, all 19 sheets, on the build with every screen change (the one before the arrow's people fix, which draws nothing new); two sheets looked at again on the final build | An agent that had not seen the changes, given the defect list; key sheets also by the author | No defects on any of the 19 sheets (225 screens). One doubt noted: the wing picture for Flying attacks is hard to name. Not shown by the tour: a left-pointing arrow, the party screen opened by CHANGE, a real badge award in a gym |

How the work was checked: the screen tour was examined before the fixes by an agent given only the
defect list (it found Jake's four problems unprompted, and the title banner), again after the
fixes, and once more on the finished build. A separate code review of the changes found that Oak
still lectured on the party screen if CHANGE was pressed in the first battle, and that CHANGE with
a single Pokémon led to a list where pressing A goes round in circles; both are fixed and tested
above.

**The whole-game run failed once on the way.** The build with every battle fix stopped after the
sixth badge: an hour of play going in and out of the water at one corner of Route 13. The cause
was older than this session and had nothing to do with battles: the arrow's map of people used
where each person started, not where they are, and a beaten wandering trainer no longer moves.
The run before it had passed only because its trainer happened to be beaten on a harmless tile.
One passing whole-game run is one sample of a game with random events, not proof. The tour tool itself had mislabelled scenes (Start menu entries that showed no menu, a
"winning" battle that was lost); it is corrected.

Not covered: nobody has played the fixed build by hand; the left-pointing arrow was not seen in
the tour (it is the right arrow flipped, and the test honours the flip); CHANGE while held in
place by Mean Look or Arena Trap.

## Not yet tested (be honest about it)
- **Very little manual play.** Jake played the opening and first battle of `v0.1.0-dev`; nobody
  has played the build with the fixes. Nearly everything above is automated. How the game *feels* to a
  child (pace, clarity of the pictures, whether the arrow is noticed) is untested.
- **No device testing.** Only the mGBA 0.10.5 core has run the ROM: not Delta, RetroArch, Pizza
  Boy, a Steam Deck or real hardware.
- Double battles, link features, the Trainer Tower and the Sevii Islands under the new rules.
- Junior preset beyond its menu and move-list checks (its puzzles are not simplified, so the arrow
  can stop at gym barriers).
- Storage filling up (party and all PC boxes full).
- Loading a save made by an older Little Trainers build after an update.

## Parent playtest checklist (first-gym demo; to be used at Milestone 3)
Sit beside the child, do not help unless they ask, and note:
1. Could they start a new game and get out of the house alone?
2. Did they understand how to pick a starter? Which one, and why?
3. In battle, did they find Attack without reading? Did they find Catch?
4. Did they ever look lost? Where? For how long before they asked for help?
5. Did any battle feel too long, or any moment upset them?
6. Did they notice the Pokémon being healed / getting stronger / evolving?
7. Could they get through Viridian Forest? Did they find Brock?
8. What made them smile? What did they ask to do again?
9. How long did they play before stopping on their own?
Record answers in this file under a dated heading.
