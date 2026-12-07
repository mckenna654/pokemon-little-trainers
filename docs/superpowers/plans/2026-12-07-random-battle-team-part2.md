# Random battle teams (part two) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** On Little and Junior, the PC shows one of each kind first with how many are owned, and boss fights
draw the rest of the team from Pokémon that are not weak to the boss's types (the Misty finding of 2026-12-06).

**Architecture:** PC: `LT_ArrangePC()` (new, `game/src/little_trainers_team.c`) runs from `EnterPokeStorage`
(`game/src/pokemon_storage_system_tasks.c:426`) before the storage UI is built; it sorts the 420 PC slots in
place (index sort, then cycle-walk with one temporary `BoxPokemon`) and fills `sKindCount[NUM_SPECIES]` (EWRAM,
party + PC, non-egg). `SetDisplayMonData` (`pokemon_storage_system_data.c`) appends ` ×N` to the gender-and-level
text when `LT_KindCount(species) >= 2`. Boss draw: `LT_DrawBattleTeam` splits the pool (minus the strongest) into
"not weak to any type of the boss's Pokémon" and "weak", shuffles each, takes the first group first.

**Spec:** `docs/superpowers/specs/2026-12-06-random-battle-team-design.md` (Grouped PC; anti-goal "boss fights
must not become routinely lost because of weak draws").

## Global Constraints
- Little and Junior only (`randomTeam`); Classic's PC and draws unchanged. Nothing released, nothing lost: the
  PC multiset is identical before and after arranging. No save-layout change.
- Australian English; rules through `little_trainers.h`; tests in `tests/emu/emu_random_team.py`.

## Review Focus
1. Eggs in the PC: kept, placed after the spares. Test in Task 1.
2. Empty PC or PC with gaps: packed from box 1 slot 1, no Pokémon dropped. Test in Task 1.
3. The cursor's current box after arranging: the PC opens on box 1 (`StorageGetCurrentBox` unchanged is fine).
4. A boss whose types every candidate is weak to: the team still fills (weak ones used). Test in Task 3.
5. Count after withdrawing/depositing inside the same visit: totals do not change (release is off on Little and
   Junior), so the count read at opening stays right.

### Task 1: Arrange the PC on opening
- Produces: `void LT_ArrangePC(void);` `u8 LT_KindCount(u16 species);`
- Order: (a) per species, the highest-level PC copy (tie: first found), in National Pokédex order
  (`SpeciesToNationalPokedexNum`); (b) the other copies, by Pokédex number then level, highest first;
  (c) eggs, in their old order; then empty slots.
- [ ] Failing tests: `test_the_pc_shows_one_of_each_kind_first` (open the PC with dupes in mixed order: the first
  N slots are N distinct species in Pokédex order, each the PC's best copy; then spares), `test_arranging_loses_nothing`
  (multiset of PC Pokémon unchanged, eggs last), `test_classic_pc_is_left_as_it_is`.
- [ ] Implement; hook first line of `EnterPokeStorage` (`if (LT_Rules()->randomTeam) LT_ArrangePC();`). Commit
  `feat: the PC shows one of each kind first`.

### Task 2: How many are owned
- [ ] Failing test `test_the_pc_says_how_many_of_a_kind_you_own`: three Pidgeys owned; open the PC on box 1
  slot 1 (a Pidgey); the storage data (`gStorage`) contains the text ` ×3` (bytes `00 B9 A3` after "Lv"); Classic
  shows no `×`.
- [ ] Implement in `SetDisplayMonData`. Look at the screen. Commit `feat: the PC says how many of a kind you own`.

### Task 3: Boss teams avoid weak match-ups
- Produces: `static bool32 IsWeakToBoss(u16 species)` (any type of any Pokémon in the boss's party hits it
  super-effectively, via `gTypeEffectiveness`, both defending types multiplied).
- [ ] Failing tests: `test_boss_teams_leave_out_kinds_weak_to_the_boss` (Misty; collection: Zapdos L40 strongest,
  six neutral kinds, five Rock/Ground/Fire kinds; 8 reseeded draws: no weak kind drawn);
  `test_boss_teams_still_fill_when_most_kinds_are_weak` (Zapdos + one neutral + five weak: team of six includes weak).
- [ ] Implement in `LT_DrawBattleTeam`. Commit `feat: boss teams avoid kinds weak to the boss`.

### Task 4: Check, docs, PR, merge, release
- [ ] `scripts/test.sh`; random-choices Junior run with Charmander (`qa_journey --play random --mode junior`):
  must pass Misty. Docs (CHANGELOG, README, ACCESSIBILITY, KNOWN_ISSUES, TESTING, PROGRESS, HANDOFF, ROADMAP);
  fresh reviewer; PR to develop; Jake asked to "finish the whole request" after "auto merge and build": merge,
  version 0.1.0-dev.10, publish patch-only pre-release.
