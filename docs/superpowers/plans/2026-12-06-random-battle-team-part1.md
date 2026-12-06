# Random battle teams (part one) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** On Little and Junior, every battle draws a random team (one of each species, its highest-level copy; the
strongest always comes to boss fights), team members that are behind get catch-up experience, and Fly works once
HM02 is owned.

**Architecture:** Rules go through `LtRules` in `game/include/little_trainers.h` / `game/src/little_trainers.c`.
The draw lives in a new `game/src/little_trainers_team.c`, called at the top of `CreateBattleStartTask`
(`game/src/battle_setup.c:213`), which every overworld battle passes through after `gBattleTypeFlags` is set. The
drawn team becomes the party by one-for-one swaps with PC slots. Catch-up experience multiplies the award in the
`getexp` command (`game/src/battle_script_commands.c`, case 2).

**Tech Stack:** pret/pokefirered C (agbcc), emulator tests in Python driving headless mGBA (`tests/emu/`).

**Spec:** `docs/superpowers/specs/2026-12-06-random-battle-team-design.md`

## Global Constraints

- Little Trainer and Junior Trainer only; Classic keeps the original rules (`LT_BattleRulesActive()` is true on
  Classic too, so every new rule needs its own `LtRules` field, off in Classic).
- Never delete or lose a Pokémon: total count (party + PC) must be identical before and after every draw.
- No save-block layout change. No new menus or prompts.
- Not in link, Battle/Trainer Tower, e-Reader, Safari, Pokédude or Old Man tutorial battles.
- Edit in `game/` on branch `little-trainers`, one `git -C game commit` per task; export with
  `scripts/export-patches.sh`. Repo branch: `feature/random-battle-team`. Australian English in docs.
- New `.c` files must be added to `game/ld_script.ld` (`.text` and `.rodata`, next to
  `src/little_trainers_nav.o`) and, if they hold EWRAM/IWRAM statics, to `game/sym_ewram.txt` / the matching sym file.

## Review Focus

1. **Collection with fewer species than a double battle needs** (two Pidgeys only, then a double trainer battle):
   the draw must still leave two fighters — add the best duplicate. Test in Task 3.
2. **Eggs and mail holders in the party:** never drawn, never moved (mail would be lost on deposit); the team fills
   the other slots. Test in Task 3.
3. **PC completely full** while the party has more Pokémon than the draw needs: nothing may be dropped; leftovers
   stay in the party. Test in Task 3.
4. **A one-Pokémon collection** (first rival battle, early game): draw is a no-op, battle starts normally. Test in
   Task 3.
5. **A high-level gift or legendary** (Lapras 25, Zapdos 50) must not make everything gain ×4: target is the
   average of the six strongest. Test in Task 2.

---

### Task 1: Rules fields and boss check

**Files:**
- Modify: `game/include/little_trainers.h` (struct `LtRules`, declarations)
- Modify: `game/src/little_trainers.c` (three preset tables, `LT_TrainerPartyCap` reuse)
- Test: `tests/emu/emu_random_team.py` (new)

**Interfaces:**
- Produces: `bool8 randomTeam;` and `u8 catchUpExpPercent;` in `struct LtRules` (Experience section, with
  comments in the file's style). Values: Little `TRUE`/`20`, Junior `TRUE`/`20`, Classic `FALSE`/`0`.
- Produces: `bool32 LT_IsBossTrainer(u16 trainerNum);` — true for trainer classes `LEADER`, `RIVAL_EARLY`,
  `RIVAL_LATE`, `ELITE_FOUR`, `CHAMPION` (the classes `LT_TrainerPartyCap` already treats specially).

- [ ] **Step 1:** Add the fields, values and `LT_IsBossTrainer`; build with `scripts/build.sh`. Expected: build
  succeeds, `.bps` verified. (No behaviour yet; covered by Tasks 2–3 tests.)
- [ ] **Step 2: Commit** `git -C game commit -am "feat: rules for random battle teams and catch-up experience"`

### Task 2: Catch-up experience

**Files:**
- Modify: `game/src/little_trainers.c`, `game/include/little_trainers.h`
- Modify: `game/src/battle_script_commands.c` (getexp case 2, after the `IsTradedMon` boost, before
  `PREPARE_WORD_NUMBER_BUFFER`)
- Test: `tests/emu/emu_random_team.py`

**Interfaces:**
- Consumes: `catchUpExpPercent` (Task 1).
- Produces: `u8 LT_CatchUpTargetLevel(void);` — average level (rounded down) of the six highest-level non-egg
  Pokémon in party + PC (all of them if fewer than six). Computed in `LT_OnBattleStart()` into a static and
  returned from there during the battle.
- Produces: `u32 LT_CatchUpExp(struct Pokemon *mon, u32 exp);` — returns `exp` unchanged when the rule is off or
  the mon's level ≥ target; otherwise `exp * min(100 + gap * catchUpExpPercent, 400) / 100`, then lowered so the
  mon's total experience does not pass `gExperienceTables[growthRate][target]`, but never below the unboosted
  `exp`.

- [ ] **Step 1: Write failing tests** in `emu_random_team.py` (use `BattleTestCase` from `emu_milestone1`, `game_at`
  checkpoints and `give_mon`/`storage_count` from `emu_qa_flows`, as `emu_modes.py` does):
  - `test_a_pokemon_behind_gains_extra_experience`: party lead level 5, five PC Pokémon at level 25 (target 25,
    gap 20: 100 + 20×20 = 500%, capped at 400%). Win a wild battle; assert the lead's gain equals
    `base_after_existing_rules * 400 // 100` (base computed as in `emu_modes.JuniorExperience`).
  - `test_no_extra_experience_at_or_above_the_target`: all six at level 20; gain equals the existing formula.
  - `test_one_high_level_pokemon_does_not_set_the_target`: one level-50 mon plus five level-10 mons, lead level 10;
    target is (50+10×5)//6 = 16; assert gain uses `100 + 6*20 = 220`%.
  - `test_classic_has_no_catch_up`: same set-up as the first, Classic preset; gain equals the existing formula.
- [ ] **Step 2:** Run `python3 -m unittest tests.emu.emu_random_team -v`. Expected: the three boost tests FAIL,
  Classic passes.
- [ ] **Step 3:** Implement both functions and the one-line hook
  `gBattleMoveDamage = LT_CatchUpExp(&gPlayerParty[gBattleStruct->expGetterMonId], gBattleMoveDamage);`
  inside `if (LT_BattleRulesActive())`.
- [ ] **Step 4:** `scripts/build.sh && python3 -m unittest tests.emu.emu_random_team tests.emu.emu_modes -v`.
  Expected: all pass (existing Junior/Little experience tests unchanged because their parties are level-equal;
  if one fails because of a level gap in its fixture, fix the fixture, not the rule).
- [ ] **Step 5: Commit** `feat: catch-up experience for Pokemon behind the strongest six`

### Task 3: Drawing the battle team

**Files:**
- Create: `game/src/little_trainers_team.c`; add to `game/ld_script.ld` (and sym file if statics)
- Modify: `game/include/little_trainers.h`, `game/src/battle_setup.c:213` (`CreateBattleStartTask`, first line)
- Test: `tests/emu/emu_random_team.py`

**Interfaces:**
- Consumes: `randomTeam`, `LT_IsBossTrainer` (Task 1); `gTrainerBattleOpponent_A`, `gBattleTypeFlags`.
- Produces: `void LT_DrawBattleTeam(void);` — returns at once unless `LT_BattleRulesActive()`, `randomTeam`, and
  none of `BATTLE_TYPE_SAFARI | BATTLE_TYPE_POKEDUDE | BATTLE_TYPE_OLD_MAN_TUTORIAL` is set.

Algorithm (the parts the tests do not pin):
1. Fixed party members: eggs and Pokémon holding mail. They stay where they are, in their order, after the team.
2. Candidates: every other Pokémon in party and PC. Per species keep the highest level; tie → one in the party,
   then the first found (party order, then box 1 slot 1 onward).
3. `slots = PARTY_SIZE - fixed`. Pick `min(slots, species)` species: for a boss (`BATTLE_TYPE_TRAINER` and
   `LT_IsBossTrainer(gTrainerBattleOpponent_A)`) the strongest candidate first; the rest uniformly at random
   (`Random()`, partial Fisher–Yates). If `BATTLE_TYPE_DOUBLE` and fewer than two were picked, add the
   highest-level remaining non-egg Pokémon (a duplicate).
4. Shuffle the picked team's order. Write the party: picked mons (party ones stay as `struct Pokemon`; PC ones via
   `BoxMonToMon`, which gives full HP), then fixed ones. Each party member not picked goes into the PC slot freed
   by a mon that came out; if more leave than came out, use `SendMonToPC`-style empty-slot search; if the PC has
   no room, that Pokémon stays in the party after the team. `CalculatePlayerPartyCount()` at the end.

- [ ] **Step 1: Write failing tests:**
  - `test_team_is_drawn_from_the_pc`: party one Bulbasaur L10, PC holds six other species L10; over 10 wild
    battles (run away each time), at least one battle's party contains a Pokémon that started in the PC.
  - `test_never_two_of_the_same_kind_and_always_the_best_copy`: collection Pidgey L5, Pidgey L20, Rattata L8,
    Spearow L9; after a battle start, the party species are distinct and the Pidgey in it is level 20.
  - `test_nothing_is_lost`: 30 Pokémon across party and PC; party count + `storage_count` and the multiset of
    (species, level, personality) are identical before and after five battles.
  - `test_the_strongest_always_comes_to_a_boss`: strongest L40 in the PC, 12 other species L10; start Brock
    (`start_trainer_battle`) five times from a checkpoint; the L40 is in the party each time.
  - `test_eggs_and_mail_stay_put`: party has an egg and a mon holding mail; after a battle both are still in the
    party and the egg is not the lead.
  - `test_one_pokemon_collection`: only the starter; battle starts and the party is unchanged.
  - `test_double_battle_with_one_kind`: collection two Pidgeys only; a double trainer battle starts with two
    fighters.
  - `test_full_pc_keeps_everyone`: PC full (every slot, as in `emu_qa_flows`), party six of one species; after a
    battle start nothing is lost and party count ≤ 6.
  - `test_classic_keeps_its_party`: Classic preset, party and PC unchanged by a battle.
- [ ] **Step 2:** Run them. Expected: all but the Classic and one-Pokémon tests FAIL.
- [ ] **Step 3:** Implement `LT_DrawBattleTeam` and call it on the first line of `CreateBattleStartTask`.
- [ ] **Step 4:** `scripts/build.sh && scripts/test.sh`. Expected: new tests pass; the existing 107 emulator tests
  pass, or any that relied on a fixed party are updated to set Classic or to check behaviour that is still true
  (list each changed test in the PR).
- [ ] **Step 5: Commit** `feat: every battle draws a random team from the whole collection`

### Task 4: Fly once HM02 is owned

**Files:**
- Modify: `game/src/little_trainers.c` (`LT_CanUseFieldMove`: `MOVE_FLY` → `ITEM_HM02_FLY`)
- Modify: `game/src/party_menu.c:2995` (`SetPartyMonFieldSelectionActions`): for `slotId == 0`, when
  `LT_CanUseFieldMove(MOVE_FLY)` and the mon does not already know Fly, append `FIELD_MOVE_FLY + CURSOR_OPTION_FIELD_MOVES`
  after the known field moves. The existing Fly set-up keeps its badge check.
- Test: `tests/emu/emu_random_team.py`

- [ ] **Step 1: Failing test** `test_fly_with_the_hm_and_no_pokemon_that_knows_it`: Little, HM02 in the bag,
  Thunder Badge (badge 3) set, no party mon knows Fly; open the party menu on the lead; the action list
  (`sPartyMenuInternal->actions`) contains the Fly option. And `test_classic_needs_a_pokemon_that_knows_fly`.
- [ ] **Step 2:** Run; expected FAIL on the first.
- [ ] **Step 3:** Implement. **Step 4:** build + run; expected PASS. Then look at the party menu screen (playtest
  skill) to check FLY shows and opens the map. **Step 5: Commit** `feat: Fly works once HM02 is owned`

### Task 5: Difficulty check, screens, docs, PR

- [ ] **Step 1:** `scripts/test.sh full` (whole game on Little). Expected: passes. Re-run the random-choices player
  (`tests/emu/qa_journey.py`, as in session 12) on Junior and Little and compare wins/losses with
  `docs/TESTING.md` session 12. If boss fights are now routinely lost or the run becomes trivially easy, tune only
  `catchUpExpPercent` (and say so).
- [ ] **Step 2:** Playtest: look at a wild battle start, a boss battle start and the party screen after a battle.
- [ ] **Step 3:** `scripts/export-patches.sh`; update `CHANGELOG.md` (Unreleased), `docs/PROGRESS.md` (session 13),
  `docs/TESTING.md` (actual results), `docs/KNOWN_ISSUES.md` (draw happens after the wild-encounter lead checks:
  Repel/Cleanse Tag/lead ability use the previous team), `ROADMAP.md`, `docs/ACCESSIBILITY.md` (random team),
  README mode descriptions.
- [ ] **Step 4:** `scripts/check-forbidden.sh --history`; commit; push `feature/random-battle-team`; open a PR to
  `develop`.
