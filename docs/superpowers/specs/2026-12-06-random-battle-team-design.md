# Random battle teams, catch-up experience and a grouped PC — design

_2026-12-06. Status: awaiting Jake's approval. Reviewed by a builder check; Jake answered its two questions._

## Intent

Jake asked: "make it so pokemon are randomised from your whole collection when you go into a fight with both
npcs or pokemon. also merge duplicate pokemon in the collection, maybe an indicator of how many youve caught",
then "maybe only select the highest level of that pokemon for battle if its a duplicate".

Every Pokémon the player catches should get used, and every battle should feel a little different. The player
still makes the choices inside a battle (ATTACK, SPECIAL, CATCH, CHANGE, RUN); only the choice of who comes
along is taken over by the game.

## Goals

1. **Random team.** Every battle that uses the player's party (wild, trainer, scripted story battles) starts
   with a team drawn at random from the whole collection: the party plus every PC box.
2. **One of each kind.** For each species only the highest-level copy can be drawn, so a team never holds two
   of the same species. Different evolution stages are different species (Pidgey and Pidgeotto can both come).
3. **Catch-up experience.** A team member below the collection's strongest Pokémon gets extra experience, more
   the further behind it is, so new catches become useful after a few battles.
4. **Grouped PC.** The PC shows each species once, with a count (for example `×3`) when more than one is owned.
5. Little Trainer and Junior Trainer only. Classic keeps the original rules.

## Non-goals

- No experience for Pokémon that stay in the PC.
- No change to the save-block layout (see `AGENTS.md`).
- No new menus or prompts in or before a battle.

## Anti-goals (a failure even if it works)

- **Any Pokémon lost or deleted.** "Merging" duplicates is a display grouping only; every copy stays saved and
  can still be found. The `keepEverything` rule stands.
- A battle that starts with no Pokémon able to fight, or a soft-lock when the collection is unusual (only eggs,
  one Pokémon, a full PC).
- Difficulty that collapses: random-choices play on Junior must still lose some and win most, as tuned on
  2026-12-04; boss fights must not become routinely lost because of weak draws.

## Approaches considered (for the level problem)

| Approach | Trade-off | Decision |
|---|---|---|
| Fully random, no help | Most variety; weak draws lose boss fights often | Rejected |
| Draw only from Pokémon near the best level | Fair fights; new catches never get used | Rejected |
| Fully random, PC Pokémon share experience | Fair fights; whole collection inflates, PC Pokémon cannot evolve | Rejected |
| **Fully random, catch-up experience for those that battled** | Growth comes from battling, evolution works normally, difficulty mostly holds; a new catch stays weak until first drawn | **Chosen by Jake** |

## Behaviour

### Drawing the team
- When: at the start of every battle with Little Trainers battle rules active (`LT_BattleRulesActive()`), from
  the existing hook `LT_OnBattleStart()` (called from `CB2_InitBattle`), or earlier if the builder finds
  something reads the party before it. Not in link, Safari, Pokédude or Old Man tutorial battles.
- Pool: every non-egg Pokémon in the party and the PC; per species keep the highest level (tie: prefer one
  already in the party, then the first found).
- Draw up to six species uniformly at random; if fewer than six species are owned, all of them come. Team order
  (and so the lead) is random.
- **Boss fights** (gym leaders, rival, Elite Four, Champion): ~~the collection's strongest Pokémon always comes;
  the other places are drawn at random as above (Jake, 2026-12-06)~~. **Changed 2026-12-07:** bosses face the
  six highest-level kinds (Jake: "Bosses get your best six"), because random-choices play on Junior with
  Charmander stalled at Brock or Misty in three runs of four with random boss teams, even with teammates
  chosen to suit the fight. A level tie goes to a kind the boss's types don't hit hard; the lead is the
  highest-level kind that suits the fight, and kinds weak to the boss go last. Ordinary trainer and wild
  battles stay fully random.
- Eggs in the party stay there (so they can still hatch) and the team fills the remaining slots.
- **The drawn team becomes the party** and stays as the party after the battle: chosen Pokémon swap places with
  the party members they replace, one for one, so the PC never overflows and nothing is lost. This keeps the
  party screen, Pokémon Centre, held items, field moves and post-battle evolution working as they do today.

### Catch-up experience
- Applies to every experience award a team member receives (the fighter's share and the bench share).
- Multiplier grows with the gap between that Pokémon's level and a **target level: the average level of the
  collection's six strongest Pokémon** (agent's call: one high-level legendary or gift such as Zapdos at 50
  must not set the target for everything). Builder's starting point: `1 + gap / 5`, capped at ×4, and never
  raising a Pokémon past the target with the boost.
  Target: a Pokémon ten levels behind catches up in roughly three to five ordinary battles. Tune with tests.
  **Changed 2026-12-07 (agent's call, Jake: "just finish it now"):** the target is the higher of that average
  and the strongest level among the Pokémon the next unbeaten gym leader sends (Lorelei's after eight badges).
  With the average alone, random-choices teams on Junior reached Brock at levels 4–13 and stalled.
- New `LtRules` fields so it can be tuned per preset, for example `randomTeam` (bool) and `catchUpExpPercent`
  (per-level boost; 0 = off).

### Field moves
- Fly works on Little and Junior as soon as the player owns HM02, like Cut, Surf, Strength, Rock Smash and
  Waterfall already do through `hmFree` (Jake, 2026-12-06). Other taught field moves (Teleport, Dig, Softboiled,
  Milk Drink, Sweet Scent) keep needing a party member that knows them; not needed to finish the game.

### Grouped PC
- On opening the PC (Little and Junior), storage is rearranged: one copy of each species, the best one held in
  the PC, fills the front boxes in Pokédex order; spare copies follow in later boxes. Nothing is released.
- Each front-box icon shows the number of that species owned (party + PC) when it is two or more.
- Withdrawing, depositing and moving still work; the next PC visit rearranges again.

## Risks found in the source (builder to handle)
- Several things read the party before `LT_OnBattleStart()` runs (`battle_main.c:620`): the lead's ability
  (`wild_encounter.c:340`), the Repel level check (`wild_encounter.c:613`), Cleanse Tag (`wild_encounter.c:733`),
  the battle transition (`battle_setup.c:542`) and the double-battle gate (`trainer_see.c:114`,
  `pokemon.c:3770`). Either draw earlier or make sure the draw leaves at least as many fighters as the gate saw
  (two for a double battle).
- `LT_BattleRulesActive()` is true on Classic too (`little_trainers.c:179`): the new rules must be off in the
  Classic preset.

## Constraints
- Stock GBA limits; source edits in `game/` only, exported as patches. Rules through `little_trainers.h`.
- Accessibility checklist in `docs/ACCESSIBILITY.md` applies.

## Left to the builder
- Exact hook point, swap mechanics, how the count is drawn on PC icons, and the catch-up curve's final numbers.
- Delivery in two steps (two PRs): random team plus catch-up experience first, grouped PC second.

## Testing
- Emulator tests: team drawn from PC; no duplicate species; highest-level copy chosen; total Pokémon count
  unchanged after battles and PC visits; eggs untouched; one-Pokémon collection works; Classic unchanged;
  catch-up experience applied and capped.
- Re-run the A-only and random-choices players on Junior and Little; whole-game run on Little.
- Look at the screens (playtest skill): battle start, party screen, PC with counts.
