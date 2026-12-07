# Accessibility: designing for a four-year-old

## Who we are building for
A child of three to six who: cannot read sentences; recognises colours, shapes, pictures and
favourite Pokémon; understands simple cause and effect; presses A a lot; opens menus by accident;
has little patience for repetition; does not understand type charts, inventories or statistics.
**Goal:** they can start the game, choose a Pokémon, explore, catch, win battles, watch evolutions
and earn badges with very little adult help.

## Rules every feature must pass
1. **No reading required** for anything on the critical path, **but the words stay.** A picture
   comes first and its word sits beside it. The pictures are there to help a child learn the
   words, not to replace reading (Jake, 2026-11-25): do not remove a word because a picture now
   says the same thing, and give a new picture its word.
2. **Mashing A is safe.** It must never discard a Pokémon or item, overwrite a save, or pick a
   harmful option. The default option is always the kind one.
3. **Nothing is lost for good.** No money loss, no permanently missed Pokémon, no released Pokémon,
   no dead ends. Losing a battle means "your Pokémon need a little rest", then try again.
4. **Short and rewarding.** Wild battles 1–3 hits, trainers 2–4, gym leaders 3–5. No grinding.
5. **Always know where to go.** A visible hint towards the next goal, without blocking free roaming.
6. **The child still plays.** Choices stay meaningful (which Pokémon, which attack, whether to
   catch). We remove friction, not agency. Not every battle is a one-hit win.
7. **Colour is never the only signal.** Shape, position or animation backs it up.
8. **Calm visuals.** No rapid flashing, no cluttered backgrounds behind important things.
9. **No engagement tricks.** No timers, streaks, daily rewards or pressure to keep playing.
10. **Still Pokémon.** Kanto, the gyms, the characters and the sense of adventure stay.

## Difficulty presets
| | Little Trainer (3–4, default) | Junior Trainer (5–6) | Classic Trainer (7+) |
| --- | --- | --- | --- |
| Catching | 4× the original odds, balls never run out, a miss costs nothing | 2× the original odds; every wild battle starts with at least one ball; a ball that misses breaks one time in four (the game says so and how many are left; with none left CATCH is hidden until the next battle) | Original |
| Damage dealt / taken | 130% / 65% | 110% / 90% | Original |
| Critical hits by opponents | Never | Original | Original |
| Type matchups | Resisted hits by the player do ¾ (not ½); super-effective hits on the player do 1.5× (not 2×); mixed matchups unchanged | The same as Little Trainer | Original |
| Rival, Elite Four, Champion bring | At most 3 Pokémon | At most 5 | Original teams |
| Ordinary trainers bring | At most 2 | At most 4 | Original teams |
| Healing | Automatic after every battle | Automatic | Pokémon Centres |
| Experience | ×2.5 (each benched Pokémon ×0.63) | ×1.25 (each benched Pokémon ×0.63) | Original |
| Catch-up experience | +20% per level below the average of the six strongest or the next gym leader's strongest, whichever is higher; at most ×4 | The same | None |
| Battle team | Random from the whole collection (party and PC), one of each kind at its best level; bosses face the six highest-level kinds, led by one that suits the fight; eggs and mail holders stay | The same | Your party |
| Battle menu | Picture buttons (ATTACK / SPECIAL / CATCH or CHANGE / RUN) | Picture buttons | Original |
| Attacks | 2 chosen for you, no PP, never miss | 2 chosen for you, PP used, can miss | Original |
| Losing | No penalty, friendly message | No money loss | Original |
| Throwing items away, releasing Pokémon | Not offered | Not offered | Original |
| Running from wild Pokémon | Always works | Always works | Original |
| Navigation help | On | On | Off |
| Typing and nicknames | Never asked | Never asked | Original |
| Learning a new move | Automatic | Automatic | Original |
| Written instructions at the start | Skipped | Skipped | Original |
| Sevii Islands side trip | Not offered | Offered | Original |
| Badge confetti | On | On | Off |
**The ladder (Jake, 2026-11-25, reset 2026-12-04):** Classic is the original game. Junior was too easy
in play, so it now has close to the original's damage (110% dealt, 90% taken), the original's critical
hits and boss teams of up to five, and keeps the kindness around battles (full healing, no status conditions, a free ball each battle, no money lost, sure
escapes) and the gentler type matchups. Little Trainer is clearly easier: 130% dealt and 65% taken,
twice the experience for battlers, boss teams of three and twice the catch odds. Nothing on Little Trainer is a certainty that was a
matter of odds in the original: common Pokémon are caught almost every time, rare ones usually
break free, and weakening one first helps.

**Menus are the same on Little and Junior (Jake, 2026-11-26):** "junior is just more easier from a
numbers standpoint instead of menus". Junior has the picture battle menu, the Start menu pictures,
no typing and automatic move learning; only the numbers above (and the original puzzles and the
Sevii Islands trip) set it apart.

**Random teams (Jake, 2026-12-06):** every battle draws the team from the whole collection, so every
catch gets used; the child still chooses what to do in the battle (attack, catch, change, run). Only the
highest-level copy of each kind is drawn, and catch-up
experience lifts Pokémon that are behind. Pokémon only swap places with the PC: none is ever lost.
Boss fights are not random (Jake, 2026-12-07): the six highest-level kinds come, led by the strongest one the
boss's types don't hit hard, so a child is not routinely sent into a gym with weak Pokémon or the wrong one
in front. The PC is tidied each time it is switched
on: one of each kind first, with "×N" for how many are owned (the number sits beside the picture and the
level; nothing is released).

A parent can change the preset at any time in OPTION → MODE. (It is not locked: a child who opens
the options could change it.) The exact numbers for every preset are in `src/little_trainers.c`.

## Wording
Pokémon get **tired**, not fainted. Losing is "Your Pokémon need a little rest!". Sentences are
three to five words: "Go through the forest!", "Find Brock!", "Win a badge!".

## Review checklist (copy into each feature's PR)
- [ ] Works without reading  - [ ] Safe under A/B mashing  - [ ] Cannot lose anything permanently
- [ ] Does not lengthen battles or add menus  - [ ] Clear next step afterwards
- [ ] Scoped to the right preset(s) through `little_trainers.h`  - [ ] Emulator test added
