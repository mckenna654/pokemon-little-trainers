"""Junior Trainer's own numbers (Jake, 2026-12-04: Junior was too easy). Damage 110%/90%, critical hits
on, less experience than Little Trainer, bosses bring up to five.
Little Trainer's numbers are checked in emu_milestone1.py, emu_types.py and emu_world.py."""
import unittest

from . import emu_catch as catching
from . import emu_types as types
from . import story
from .checkpoints import game_at
from .emu_milestone1 import BattleTestCase, SCRATCH, TOUGH, WON

VAR_LT_DIFFICULTY, LITTLE, JUNIOR = 0x4029, 0, 1
BUG_CATCHER_GREG, LASS_MEGAN, LORELEI, CHAMPION_FIRST_SQUIRTLE = 106, 130, 410, 438
SLASH, MEWTWO = 163, 150          # Mewtwo: the hardest to catch, so a test can miss as often as it likes
STATUS2_FOCUS_ENERGY = 1 << 20


class JuniorDamage(types.ExchangeTestCase):
    def test_damage_both_ways_with_the_gentler_type_matchups(self):
        dealt, taken, s = self.exchange(SCRATCH, (types.TYPE_GRASS,) * 2, types.EMBER, (types.TYPE_ROCK,) * 2, mode=JUNIOR)
        self.expect(dealt, taken, s, (SCRATCH, [types.HALF], (3, 2)), (types.EMBER, [types.DOUBLE], (3, 4)),
                    110, 90, foe_crits=True)

    def critical_hits(self, mode, turns=20):
        """How many of the foe's Slashes are critical: a critical hit does twice the damage, and the
        random roll only varies it by 15%, so the two kinds cannot be confused."""
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, mode)
        g.edit_party_mon(0, moves=[SCRATCH, 0, 0, 0])
        story.find_wild_battle(g)
        self.assertTrue(g.wait_action_menu())
        me, foe = self.mon(0), self.mon(1)
        hits = []
        for _ in range(turns):
            for slot in range(4):                       # set-up: the foe only knows Slash, and is pumped up
                g.w16(foe + 0x0C + 2 * slot, SLASH if slot == 0 else 0)
            g.w8(foe + 0x24, 20)
            g.w16(foe + 2, 60)
            g.w32(foe + 0x50, g.r32(foe + 0x50) | STATUS2_FOCUS_ENERGY)
            g.w8(me + 0x24, 35)                         # set-up: Scratch never runs out on Junior
            g.set_battle_hp(0, TOUGH)
            g.set_battle_hp(1, TOUGH)
            g.attack()
            self.assertTrue(g.wait_action_menu(), "set-up: both survive the turn")
            if g.last_move(1) == SLASH and g.battle_mon(0)["hp"] < TOUGH:
                hits.append(TOUGH - g.battle_mon(0)["hp"])
        self.assertGreater(len(hits), turns // 2, "set-up: the foe really used Slash")
        return sum(hit > 1.5 * min(hits) for hit in hits)

    def test_opponents_can_land_critical_hits(self):
        self.assertGreater(self.critical_hits(JUNIOR), 0)

    def test_little_trainer_still_has_no_critical_hits_from_opponents(self):
        self.assertEqual(self.critical_hits(LITTLE), 0)


class JuniorExperience(BattleTestCase):
    def test_battler_and_bench_experience(self):
        g = self.g
        story.find_wild_battle(g)                       # caught on Little Trainer: not what is tested
        self.assertTrue(g.wait_action_menu())
        g.catch()
        g.advance_text(g.free_to_move, what="control after catching")
        self.assertEqual(g.party_count(), 2)
        g.set_var(VAR_LT_DIFFICULTY, JUNIOR)
        before = {m.personality: m.exp for m in g.party()}
        levels = [m.level for m in g.party()]
        story.find_wild_battle(g)
        self.assertTrue(g.wait_action_menu())
        order = [m.personality for m in g.party()]          # the team's order is drawn at random
        levels = [next(m.level for m in g.party() if m.personality == p) for p in order]
        enemy = g.battle_mon(1)
        self.assertEqual(self.fight(), WON)
        after = {m.personality: m.exp for m in g.party()}
        lead, bench = [after[p] - before[p] for p in order]
        base = {16: 55, 19: 57}[enemy["species"]] * enemy["level"] // 7
        # catch-up experience (emu_random_team.py): +20% per level below the average of the strongest six or the
        # next gym leader's strongest (no badges yet: Brock's Onix, 14), whichever is higher
        target = max(sum(levels) // len(levels), 14)
        catch_up = [min(100 + max(0, target - lv) * 20, 400) for lv in levels]
        self.assertEqual(lead, base * 125 // 100 * catch_up[0] // 100)
        self.assertEqual(bench, max(1, base * 50 // 100) * 125 // 100 * catch_up[1] // 100)


class JuniorBalls(unittest.TestCase):
    """Jake (2026-12-04): on Junior a ball that misses is sometimes used up (25%),
    and the game says so and how many are left."""
    setUp, tearDown = catching.Catching.setUp, catching.Catching.tearDown
    meet, throws_from_the_same_moment = catching.Catching.meet, catching.Catching.throws_from_the_same_moment

    def ball_use(self, mode, throws=40):
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, mode)
        g.give_item(catching.POKE_BALL, 50)
        self.meet(catching.ONIX)
        before, used = g.ball_count(), 0
        for _ in self.throws_from_the_same_moment(throws):
            used += before - g.ball_count()
        return used

    def test_about_one_thrown_ball_in_four_is_used_up(self):
        used = self.ball_use(JUNIOR)                    # 10 expected, limits about 3.5 standard deviations away
        self.assertGreaterEqual(used, 2, f"{used} of 40")
        self.assertLessEqual(used, 20, f"{used} of 40")

    def test_little_trainer_never_uses_a_ball_up(self):
        self.assertEqual(self.ball_use(LITTLE, 20), 0)

    def throw_and_read(self):
        """One throw. Returns every battle message shown on the way, decoded."""
        g, seen = self.g, set()
        chars = {0x00: " ", 0xAB: "!", 0xFE: "/"}
        chars.update({0xA1 + i: str(i) for i in range(10)})
        chars.update({0xBB + i: chr(65 + i) for i in range(26)})
        chars.update({0xD5 + i: chr(97 + i) for i in range(26)})

        def message():
            raw = g.read(g.sym("gDisplayedStringBattle"), 60)
            text = "".join(chars.get(b, "?") for b in raw.split(b"\xff")[0])
            if "ball broke" in text and text not in seen:
                g.frames(50)                            # the message types itself out: picture it whole
                g.shot("junior-ball-broke-" + text.split("/")[1].split()[0])
            seen.add(text)
            return g.battle_outcome() == 7 or g.at_action_menu() or not g.in_battle()

        g.press_button(g.CATCH)
        g.run_until(message, mash="B", step=4, max_frames=3600, what="the throw to finish")
        return seen

    def test_the_game_says_the_ball_broke_and_how_many_are_left(self):
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, JUNIOR)
        g.give_item(catching.POKE_BALL, 3)
        self.meet(MEWTWO)
        before, told = g.ball_count(), []
        for _ in range(80):
            if not before:
                break
            g.set_battle_hp(0, TOUGH)
            seen = self.throw_and_read()
            self.assertNotEqual(g.battle_outcome(), 7, "set-up: still not caught")
            g.wait_action_menu()
            broke = [m for m in seen if "ball broke" in m]
            self.assertEqual(bool(broke), g.ball_count() < before, "the message and the bag agree")
            if broke:
                told.append(broke[-1])
            before = g.ball_count()
        self.assertEqual(told, ["The ball broke!/2 balls left!", "The ball broke!/1 ball left!",
                                "The ball broke!/No balls left!"])

    def test_with_no_balls_left_catch_is_gone_until_the_next_battle(self):
        g = self.g
        g.set_var(VAR_LT_DIFFICULTY, JUNIOR)
        self.meet(MEWTWO)
        self.assertEqual(g.ball_count(), 1, "one free ball to start with")
        for _ in range(60):
            g.set_battle_hp(0, TOUGH)
            self.assertFalse(g.throw_ball(), "set-up: still not caught")
            if g.ball_count() == 0:
                break
        self.assertEqual(g.ball_count(), 0, "the ball was used up in the end")
        self.assertTrue(g.wait_action_menu())
        self.assertNotEqual(g.menu_cursor(), g.CATCH, "the ring moved off CATCH by itself")
        for button in ("RIGHT", "RIGHT", "LEFT", "LEFT", "LEFT"):
            g.press(button, wait=8)
            self.assertNotEqual(g.menu_cursor(), g.CATCH, "CATCH cannot be chosen")
        g.shot("junior-no-balls-left")
        g.run_away()
        g.advance_text(g.free_to_move, what="control after running")
        self.meet(MEWTWO)
        self.assertEqual(g.ball_count(), 1, "a new free ball for the next battle")


class JuniorTeams(unittest.TestCase):
    def team_size(self, trainer):
        g = game_at("route1")
        try:
            g.set_var(VAR_LT_DIFFICULTY, JUNIOR)
            g.start_trainer_battle(trainer)
            return len(g.enemy_party())
        finally:
            g.close()

    def test_ordinary_trainers_bring_up_to_four(self):
        self.assertEqual(self.team_size(BUG_CATCHER_GREG), 4, "four in the original")
        self.assertEqual(self.team_size(LASS_MEGAN), 4, "five in the original")

    def test_bosses_bring_up_to_five(self):
        self.assertEqual(self.team_size(LORELEI), 5)
        self.assertEqual(self.team_size(CHAMPION_FIRST_SQUIRTLE), 5, "six in the original")


if __name__ == "__main__":
    unittest.main()
