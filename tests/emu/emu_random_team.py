"""Random battle teams and catch-up experience (Jake, 2026-12-06; design in
docs/superpowers/specs/2026-12-06-random-battle-team-design.md).

Little and Junior: every battle draws its team at random from the whole collection (party and PC), one of each
species, its highest-level copy; bosses always face the strongest Pokemon. A team member below the target level
(the average of the collection's six strongest) gets extra experience: +20% per level behind, at most x4."""
import struct
import unittest

from .checkpoints import game_at
from .emu_milestone1 import BattleTestCase
from .emu_qa_flows import BOXES, BOX_MON, PER_BOX, give_mon, open_pc, open_start_entry
from .firered import Mon

VAR_LT_DIFFICULTY, LITTLE, JUNIOR, CLASSIC = 0x4029, 0, 1, 2
PIDGEY, RATTATA, SPEAROW, ZAPDOS = 16, 19, 21, 145
PARTY_SIZE = 6
KINDS = [10, 13, 19, 21, 23, 25, 27, 29, 32, 35, 37, 39, 41, 43, 46, 48, 50, 52, 54, 56]    # never the starter (4)
ORANGE_MAIL = 121
TRAINER_LEADER_BROCK, TRAINER_LEADER_MISTY, TRAINER_TWINS_ELI_ANNE = 414, 415, 484
TRAINER_ELITE_FOUR_AGATHA = 412
ITEM_HM02_FLY, MOVE_FLY, FLY_ACTION = 340, 19, 18 + 2   # CURSOR_OPTION_FIELD_MOVES + FIELD_MOVE_FLY
START_POKEMON = 1                                        # entry id in sStartMenuOrder
DIG, TELEPORT, FLASH, CUT = 91, 100, 148, 15
CANCEL1, SWITCH = 2, 1                                   # CURSOR_OPTION_CANCEL1, CURSOR_OPTION_SWITCH
PIDGEY_EXP_YIELD = 55
RULES = {LITTLE: (250, 25), JUNIOR: (125, 50), CLASSIC: (100, 0)}     # expPercent, benchExpPercent
CATCH_UP_PER_LEVEL, CATCH_UP_MAX = {LITTLE: 20, JUNIOR: 20, CLASSIC: 0}, 400
MEDIUM_SLOW = lambda n: 6 * n ** 3 // 5 - 15 * n ** 2 + 100 * n - 140      # Charmander's experience curve


class CatchUpExperience(BattleTestCase):
    def collection(self, *mons):
        """Add (species, level) Pokemon; the starter stays first. More than six spill into the PC."""
        for species, level in mons:
            give_mon(self.g, species, level)

    def battle_gain(self, mode):
        """Win a battle against a level-3 Pidgey and return (starter's experience gain, whether it fought)."""
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, mode)
        starter = g.party()[0]
        g.start_wild_battle(PIDGEY, 3)
        self.assertTrue(g.wait_action_menu())
        fought = g.party()[0].personality == starter.personality
        while g.wait_action_menu():
            g.attack() if mode != CLASSIC else g.use_move(0)     # Classic has the original FIGHT menu
        g.advance_text(g.free_to_move, what="control after battle")
        after = next(m for m in g.party() if m.personality == starter.personality)
        return after.exp - starter.exp, fought, starter.level

    @staticmethod
    def expected(mode, fought, level, target):
        exp_percent, bench_percent = RULES[mode]
        base = PIDGEY_EXP_YIELD * 3 // 7
        e = base if fought else max(1, base * bench_percent // 100)
        e = e * exp_percent // 100
        gap = target - level
        if CATCH_UP_PER_LEVEL[mode] and gap > 0:
            e = e * min(100 + gap * CATCH_UP_PER_LEVEL[mode], CATCH_UP_MAX) // 100
        return e

    def test_a_pokemon_behind_gains_extra_experience(self):
        self.collection(*[(SPEAROW, 25)] * 6)                 # six strongest all level 25: target 25
        gain, fought, level = self.battle_gain(LITTLE)
        self.assertLess(level, 15, "set-up: well behind the target")
        self.assertEqual(gain, self.expected(LITTLE, fought, level, 25))
        self.assertGreater(gain, self.expected(LITTLE, fought, level, level))

    def raise_starter(self, level, exp=None):
        """Set-up: the starter (Charmander, medium-slow) at a level above Brock's (14)."""
        self.g.edit_party_mon(0, level=level, exp=MEDIUM_SLOW(level) if exp is None else exp)

    def test_no_extra_experience_at_or_above_the_target(self):
        self.raise_starter(20)
        self.collection(*[(SPEAROW, 20)] * 5)
        gain, fought, level = self.battle_gain(LITTLE)
        self.assertEqual(level, 20)
        self.assertEqual(gain, self.expected(LITTLE, fought, level, level))

    def test_one_high_level_pokemon_does_not_set_the_target(self):
        self.collection((ZAPDOS, 50), *[(SPEAROW, 10)] * 5)
        gain, fought, level = self.battle_gain(LITTLE)
        target = (50 + 10 * 5) // 6                            # 16, not 50
        self.assertEqual(gain, self.expected(LITTLE, fought, level, target))

    def test_the_boost_never_carries_a_pokemon_past_the_target(self):
        level = 20
        self.collection(*[(SPEAROW, level + 1)] * 6)          # target one level up: boost 120%
        ceiling = MEDIUM_SLOW(level + 1)
        self.raise_starter(level, exp=ceiling - 2)             # set-up: two points short of the target level
        gain, fought, level = self.battle_gain(LITTLE)
        unboosted = self.expected(LITTLE, fought, level, level)
        self.assertGreater(unboosted, 2, "set-up: the award alone reaches the target")
        self.assertEqual(gain, unboosted, "the boost stops at the target; the award itself is never cut")

    def test_catch_up_aims_at_the_next_gym_leader(self):
        """2026-12-07: with experience spread over every catch, random-choices teams reached Brock at levels 4-13.
        Pokemon behind the next gym leader's strongest (Brock's Onix, 14) catch up even when all are behind."""
        gain, fought, level = self.battle_gain(JUNIOR)
        self.assertLess(level, 14)
        self.assertEqual(gain, self.expected(JUNIOR, fought, level, 14))

    def test_each_badge_moves_the_target_on(self):
        self.g.give_badges(1)                                  # Brock beaten: Misty's Starmie, 21
        gain, fought, level = self.battle_gain(JUNIOR)
        self.assertEqual(gain, self.expected(JUNIOR, fought, level, 21))

    def test_junior_catches_up_too(self):
        self.collection(*[(SPEAROW, 25)] * 6)
        gain, fought, level = self.battle_gain(JUNIOR)
        self.assertEqual(gain, self.expected(JUNIOR, fought, level, 25))

    def test_classic_has_no_catch_up(self):
        self.collection(*[(SPEAROW, 25)] * 6)
        gain, fought, level = self.battle_gain(CLASSIC)
        self.assertTrue(fought)
        self.assertEqual(gain, self.expected(CLASSIC, True, level, level))


def give_egg(g, species):
    g.run_script([0x7A, species & 0xFF, species >> 8])                      # giveegg


def give_mon_holding(g, species, level, item):
    g.run_script([0x79, species & 0xFF, species >> 8, level, item & 0xFF, item >> 8] + [0] * 9)    # givemon


def party_raw(g):
    return [g.read(g.sym("gPlayerParty") + 100 * i, 100) for i in range(g.party_count())]


def collection(g):
    """Every Pokemon in the party and the PC as (personality, species, exp, is_egg), sorted."""
    mons = [(Mon(raw), raw[19] & 4) for raw in party_raw(g)]
    base = g.r32(g.sym("gPokemonStoragePtr")) + 4
    raw = g.read(base, BOXES * PER_BOX * BOX_MON)
    for i in range(BOXES * PER_BOX):
        box_mon = raw[i * BOX_MON:(i + 1) * BOX_MON]
        if box_mon[19] & 2:                                                  # has a species
            mons.append((Mon(box_mon + bytes(20)), box_mon[19] & 4))
    return sorted((m.personality, m.species, m.exp, bool(egg)) for m, egg in mons)


def rekey(box_mon, i):
    """A copy of an 80-byte BoxPokemon with a new personality (same substruct order), re-encrypted."""
    raw = bytearray(box_mon)
    personality, ot_id = struct.unpack_from("<II", raw, 0)
    plain = [w ^ personality ^ ot_id for w in struct.unpack_from("<12I", raw, 32)]
    new = personality % 24 + 24 * (i + 1)
    struct.pack_into("<I", raw, 0, new)
    struct.pack_into("<12I", raw, 32, *[w ^ new ^ ot_id for w in plain])
    return bytes(raw)


class RandomTeam(unittest.TestCase):
    def setUp(self):
        self.g = game_at("route1")

    def tearDown(self):
        self.g.close()

    def wild_battle_team(self, mode=LITTLE):
        """Start a wild battle, return the party as the battle starts, then run away."""
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, mode)
        g.start_wild_battle(PIDGEY, 3)
        self.assertTrue(g.wait_action_menu())
        team = g.party()
        while g.wait_action_menu():                                          # running can fail on Classic
            g.run_away() if mode != CLASSIC else g.choose_action(3)
        g.advance_text(g.free_to_move, what="control after running away")
        return team

    def test_team_is_drawn_from_the_pc(self):
        g = self.g
        for species in KINDS[:11]:                                           # party of six, six more in the PC
            give_mon(g, species, 10)
        in_pc = {p for p, *_ in collection(g)} - {m.personality for m in g.party()}
        self.assertEqual(len(in_pc), 6)
        drawn = set()
        for _ in range(10):
            drawn |= {m.personality for m in self.wild_battle_team()}
        self.assertTrue(drawn & in_pc)

    def test_never_two_of_the_same_kind_and_always_the_best_copy(self):
        g = self.g
        for species, level in [(PIDGEY, 5), (RATTATA, 8), (SPEAROW, 9), (PIDGEY, 20)]:
            give_mon(g, species, level)
        team = self.wild_battle_team()
        species = [m.species for m in team]
        self.assertEqual(len(species), len(set(species)))
        self.assertEqual([m.level for m in team if m.species == PIDGEY], [20])

    def test_nothing_is_lost(self):
        g = self.g
        for i in range(29):
            give_mon(g, KINDS[i % 8], 5 + i)
        before = collection(g)
        self.assertEqual(len(before), 30)
        for _ in range(5):
            self.wild_battle_team()
        self.assertEqual(collection(g), before)

    def boss_collection(self):
        g = self.g
        for species in KINDS[:5]:
            give_mon(g, species, 10)
        give_mon(g, ZAPDOS, 40)                                              # party is full: into the PC
        for species in KINDS[5:] + [60, 63, 66, 69, 72, 74, 77, 79, 81, 84]:  # 30 kinds in all
            give_mon(g, species, 10)

    def reseed(self, seed):
        self.g.w32(self.g.sym("gRngValue"), seed)                           # set-up: a different draw each time

    def test_the_strongest_always_comes_to_a_boss(self):
        for seed in (1, 77, 1234, 99999, 31337, 5, 424242, 8):
            self.boss_collection()
            self.reseed(seed)
            self.g.start_trainer_battle(TRAINER_LEADER_BROCK)
            self.assertTrue(self.g.wait_action_menu())
            self.assertIn(ZAPDOS, [m.species for m in self.g.party()], f"seed {seed}")
            self.g.close()
            self.g = game_at("route1")

    def test_the_strongest_is_not_always_drawn_for_an_ordinary_battle(self):
        """The control for the test above: with 30 kinds a random six leave the strongest out most times."""
        self.boss_collection()
        left_out = 0
        for seed in (1, 77, 1234, 99999, 31337, 5, 424242, 8):
            self.reseed(seed)
            left_out += ZAPDOS not in [m.species for m in self.wild_battle_team()]
        self.assertGreater(left_out, 0)

    # Misty's Staryu and Starmie are Water and Psychic. The Charmander already in the party (the checkpoint's
    # starter) is Fire, so it is one of the kinds weak to her.
    NOT_WEAK_TO_MISTY = [10, 16, 19, 21, 25, 39]          # Caterpie, Pidgey, Rattata, Spearow, Pikachu, Jigglypuff
    WEAK_TO_MISTY = [74, 27, 37, 50, 77]                  # Geodude, Sandshrew, Vulpix, Diglett, Ponyta

    def misty_team(self, kinds, seed, trainer=TRAINER_LEADER_MISTY):
        g = self.g
        give_mon(g, ZAPDOS, 40)                                              # the strongest
        for species in kinds:
            give_mon(g, species, 10)
        self.reseed(seed)
        g.start_trainer_battle(trainer)
        self.assertTrue(g.wait_action_menu())
        team = [m.species for m in g.party()]
        g.close()
        self.g = game_at("route1")
        return team

    def test_boss_teams_leave_out_kinds_weak_to_the_boss(self):
        """2026-12-06: random draws of Geodude and the like lost to Misty eleven times running on Junior."""
        for seed in (1, 77, 1234, 99999, 31337, 5, 424242, 8):
            team = self.misty_team(self.NOT_WEAK_TO_MISTY + self.WEAK_TO_MISTY, seed)
            self.assertEqual(len(team), PARTY_SIZE, f"seed {seed}")
            self.assertIn(ZAPDOS, team, f"seed {seed}")
            self.assertEqual([s for s in team if s in self.WEAK_TO_MISTY + [4]], [], f"seed {seed}: {team}")

    def test_only_the_pokemon_a_boss_sends_count(self):
        """On Little, Agatha sends only her last three (Haunter, Arbok, Gengar: Ghost and Poison). Her Golbat stays
        home, so its Flying type must not push out Fighting and Bug kinds (review finding, 2026-12-07)."""
        hit_only_by_flying = [66, 56, 10, 13, 48]        # Machop, Mankey, Caterpie, Weedle, Venonat
        weak_to_agatha = [63, 64, 92, 96, 102]           # Abra, Kadabra, Gastly, Drowzee, Exeggcute
        for seed in (1, 77, 1234, 99999, 31337, 5, 424242, 8):
            team = self.misty_team(hit_only_by_flying + weak_to_agatha, seed, TRAINER_ELITE_FOUR_AGATHA)
            self.assertEqual(len(team), PARTY_SIZE, f"seed {seed}")
            self.assertEqual([s for s in team if s in weak_to_agatha], [], f"seed {seed}: {team}")

    def test_boss_teams_lead_with_the_strongest_and_send_weak_kinds_last(self):
        """2026-12-07: with seven kinds two weak ones still had to come, and a random order led with Geodude (four
        times weak to Water) in five of ten losses to Misty."""
        for seed in (1, 77, 1234, 99999, 31337, 5, 424242, 8):
            team = self.misty_team([PIDGEY, RATTATA] + self.WEAK_TO_MISTY, seed)
            self.assertEqual(team[0], ZAPDOS, f"seed {seed}: {team}")
            self.assertEqual(sorted(team[1:3]), [PIDGEY, RATTATA], f"seed {seed}: {team}")

    def test_bosses_face_your_six_highest_level_kinds(self):
        """Jake, 2026-12-07: "Bosses get your best six". Random-choices play on Junior with Charmander stalled at
        Brock or Misty in three runs of four with a random boss team."""
        levels = {10: 12, 16: 14, 19: 16, 21: 18, 25: 20, 39: 22, 52: 24, 54: 26}   # none weak to Misty
        best_six = sorted(sorted(levels, key=levels.get)[-6:])
        for seed in (1, 77, 1234, 99999):
            g = self.g
            for species, level in levels.items():
                give_mon(g, species, level)
            self.reseed(seed)
            g.start_trainer_battle(TRAINER_LEADER_MISTY)
            self.assertTrue(g.wait_action_menu())
            team = [m.species for m in g.party()]
            g.close()
            self.g = game_at("route1")
            self.assertEqual(sorted(team), best_six, f"seed {seed}")
            self.assertEqual(team[0], 54, f"seed {seed}: the highest level leads")

    def test_a_strongest_weak_to_the_boss_comes_but_does_not_lead(self):
        """2026-12-07: Charmander, level with the others, led against Brock's rock Pokemon and lost eight times."""
        for seed in (1, 77, 1234, 99999):
            g = self.g
            for species, level in [(74, 30), (PIDGEY, 10), (RATTATA, 12), (37, 9), (50, 9)]:
                give_mon(g, species, level)                       # Geodude is the strongest, and four times weak
            self.reseed(seed)
            g.start_trainer_battle(TRAINER_LEADER_MISTY)
            self.assertTrue(g.wait_action_menu())
            team = [(m.species, m.level) for m in g.party()]
            g.close()
            self.g = game_at("route1")
            self.assertEqual([s for s, _ in team[:2]], [RATTATA, PIDGEY], f"seed {seed}: {team}")
            self.assertIn((74, 30), team, f"seed {seed}: the strongest still comes")

    def test_boss_teams_still_fill_when_most_kinds_are_weak(self):
        for seed in (1, 77, 1234, 99999, 31337, 5, 424242, 8):
            team = self.misty_team([PIDGEY] + self.WEAK_TO_MISTY, seed)
            self.assertEqual(len(team), PARTY_SIZE, f"seed {seed}")
            self.assertIn(ZAPDOS, team, f"seed {seed}")
            self.assertIn(PIDGEY, team, f"seed {seed}: the one kind not weak to Misty always comes")

    def test_eggs_and_mail_stay_put(self):
        g = self.g
        give_egg(g, PIDGEY)
        give_mon_holding(g, RATTATA, 6, ORANGE_MAIL)
        for species in KINDS[2:8]:
            give_mon(g, species, 10)
        egg = next(m.personality for m, raw in zip(g.party(), party_raw(g)) if raw[19] & 4)
        mail = next(m.personality for m in g.party() if m.item == ORANGE_MAIL)
        team = self.wild_battle_team()
        self.assertIn(egg, [m.personality for m in team])
        self.assertIn(mail, [m.personality for m in team])
        self.assertNotEqual(team[0].personality, egg)

    def test_one_pokemon_collection(self):
        starter = self.g.party()[0].personality
        team = self.wild_battle_team()
        self.assertEqual([m.personality for m in team], [starter])

    def test_double_battle_with_one_kind(self):
        g = self.g
        g.edit_party_mon(0, species=PIDGEY)                                  # set-up: the collection is two Pidgeys
        give_mon(g, PIDGEY, 4)
        g.set_var(VAR_LT_DIFFICULTY, LITTLE)
        g.start_trainer_battle(TRAINER_TWINS_ELI_ANNE)
        self.assertTrue(g.wait_action_menu())
        self.assertEqual(len([m for m in g.party() if m.hp > 0]), 2)

    def test_full_pc_keeps_everyone(self):
        g = self.g
        for species in KINDS[:5]:
            give_mon(g, species, 5)
        template = bytearray(g.read(g.sym("gPlayerParty") + 100, BOX_MON))   # set-up: every PC slot holds a
        base = g.r32(g.sym("gPokemonStoragePtr")) + 4                          # different copy of party slot 2
        strong = rekey(template, 0)
        for i in range(BOXES * PER_BOX):
            raw = Mon.patch(rekey(template, i) + bytes(20), exp=(100000 if i == 0 else None))[:BOX_MON]
            for j in range(0, BOX_MON, 4):
                g.w32(base + i * BOX_MON + j, struct.unpack_from("<I", raw, j)[0])
        before = collection(g)
        self.assertEqual(len(before), 6 + BOXES * PER_BOX)
        team = self.wild_battle_team()
        self.assertIn(Mon(strong + bytes(20)).personality, [m.personality for m in team], "set-up: the strong PC copy is drawn")
        self.assertLessEqual(len(team), 6)
        self.assertEqual(collection(g), before)

    def test_classic_keeps_its_party(self):
        g = self.g
        for species in KINDS[:11]:
            give_mon(g, species, 10)
        party = [m.personality for m in g.party()]
        before = collection(g)
        team = self.wild_battle_team(CLASSIC)
        self.assertEqual([m.personality for m in team], party)
        self.assertEqual(collection(g), before)


class FlyWithTheHM(unittest.TestCase):
    """Random teams mean the Pokemon that knows Fly is often not in the party: on Little and Junior, owning
    HM02 is enough, as for Cut, Surf and Strength."""
    setUp, tearDown = RandomTeam.setUp, RandomTeam.tearDown

    def lead_actions(self, mode):
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, mode)
        g.give_item(ITEM_HM02_FLY)
        g.give_badges(3)                                                    # Fly needs the Thunder Badge
        self.assertNotIn(MOVE_FLY, g.party()[0].moves)
        open_start_entry(g, START_POKEMON)
        g.press("A", wait=90)                                               # the party screen
        g.press("A", wait=40)                                               # the lead's action list
        menu = g.r32(g.sym("sPartyMenuInternal"))
        return list(g.read(menu + 15, g.r8(menu + 23)))

    def test_fly_with_the_hm_and_no_pokemon_that_knows_it(self):
        self.assertIn(FLY_ACTION, self.lead_actions(LITTLE))

    def test_a_lead_with_four_field_moves_still_has_cancel(self):
        """The action list holds eight entries: SUMMARY, four field moves, SWITCH, ITEM, CANCEL. FLY must not
        push CANCEL past the end."""
        g = self.g
        give_mon(g, PIDGEY, 5)                                              # SWITCH is offered
        g.edit_party_mon(0, moves=[DIG, TELEPORT, FLASH, CUT])
        actions = self.lead_actions(LITTLE)
        self.assertLessEqual(len(actions), 8)
        self.assertEqual(actions[-1], CANCEL1)
        self.assertIn(SWITCH, actions)

    def test_classic_needs_a_pokemon_that_knows_fly(self):
        self.assertNotIn(FLY_ACTION, self.lead_actions(CLASSIC))


def pc_slots(g):
    """The PC in slot order: (species, exp, personality, is_egg) for every slot holding a Pokemon, and the slot."""
    base = g.r32(g.sym("gPokemonStoragePtr")) + 4
    raw = g.read(base, BOXES * PER_BOX * BOX_MON)
    out = []
    for i in range(BOXES * PER_BOX):
        box_mon = raw[i * BOX_MON:(i + 1) * BOX_MON]
        if box_mon[19] & 2:
            m = Mon(box_mon + bytes(20))
            out.append((i, m.species, m.exp, m.personality, bool(box_mon[19] & 4)))
    return out


class GroupedPC(unittest.TestCase):
    """Jake (2026-12-06): "merge duplicate pokemon in the collection, maybe an indicator of how many youve
    caught". On Little and Junior the PC shows one of each kind first, then the spare copies; nothing is released."""
    setUp, tearDown = RandomTeam.setUp, RandomTeam.tearDown

    def fill(self):
        g = self.g
        for species in (10, 13, 16, 19, 21):                                  # the party is full
            give_mon(g, species, 5)
        for species, level in [(41, 9), (16, 12), (25, 7), (41, 15), (16, 3), (13, 20), (25, 11), (16, 30)]:
            give_mon(g, species, level)                                         # into the PC, in no order
        give_egg(g, PIDGEY)

    def test_the_pc_shows_one_of_each_kind_first(self):
        g = self.g
        self.fill()
        before = pc_slots(g)
        open_pc(g)
        after = pc_slots(g)
        kinds = sorted({s for _, s, _, _, egg in before if not egg})
        front = after[:len(kinds)]
        self.assertEqual([s for _, s, _, _, _ in front], kinds, "one of each kind, in Pokedex order")
        self.assertEqual([i for i, *_ in after], list(range(len(after))), "packed from box 1, slot 1")
        for _, species, exp, _, _ in front:
            self.assertEqual(exp, max(e for _, s, e, _, egg in before if s == species and not egg), "the best copy")
        spares = after[len(kinds):]
        self.assertTrue(spares[-1][4], "the egg comes last")
        self.assertEqual([s for _, s, _, _, egg in spares if not egg], sorted(s for _, s, _, _, egg in spares if not egg))

    def test_arranging_loses_nothing(self):
        g = self.g
        self.fill()
        before = collection(g)
        open_pc(g)
        self.assertEqual(collection(g), before)

    def open_storage(self):
        """Switch the PC on and choose MOVE POKEMON: the cursor starts on box 1, slot 1."""
        g = self.g
        open_pc(g)
        for _ in range(2):
            g.press("DOWN", wait=10)
        g.press("A", wait=200)

    def storage_text(self):
        g = self.g
        return g.read(g.r32(g.sym("gStorage")), 0x2000)

    def test_the_pc_says_how_many_of_a_kind_you_own(self):
        g = self.g
        for species in (10, 13, 19, 21, 23):
            give_mon(g, species, 5)
        for level in (4, 6, 9):
            give_mon(g, PIDGEY, level)                                       # three Pidgeys in the PC
        self.open_storage()
        self.assertEqual(pc_slots(g)[0][1], PIDGEY, "set-up: the cursor is on a Pidgey")
        self.assertTrue(bytes([0x00, 0xB9, 0xA4]) in self.storage_text(), "' x3' after the level")

    def test_classic_pc_does_not_count(self):
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, CLASSIC)
        for species in (10, 13, 19, 21, 23):
            give_mon(g, species, 5)
        for level in (4, 6, 9):
            give_mon(g, PIDGEY, level)
        self.open_storage()
        self.assertFalse(bytes([0x00, 0xB9]) in self.storage_text(), "no count on Classic")

    def test_classic_pc_is_left_as_it_is(self):
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, CLASSIC)
        self.fill()
        before = pc_slots(g)
        open_pc(g)
        self.assertEqual(pc_slots(g), before)


if __name__ == "__main__":
    unittest.main()
