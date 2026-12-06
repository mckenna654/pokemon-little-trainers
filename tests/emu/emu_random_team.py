"""Random battle teams and catch-up experience (Jake, 2026-12-06; design in
docs/superpowers/specs/2026-12-06-random-battle-team-design.md).

Little and Junior: every battle draws its team at random from the whole collection (party and PC), one of each
species, its highest-level copy; bosses always face the strongest Pokemon. A team member below the target level
(the average of the collection's six strongest) gets extra experience: +20% per level behind, at most x4."""
import unittest

from .emu_milestone1 import BattleTestCase
from .emu_qa_flows import give_mon

VAR_LT_DIFFICULTY, LITTLE, JUNIOR, CLASSIC = 0x4029, 0, 1, 2
PIDGEY, SPEAROW, ZAPDOS = 16, 21, 145
PIDGEY_EXP_YIELD = 55
RULES = {LITTLE: (250, 25), JUNIOR: (125, 50), CLASSIC: (100, 0)}     # expPercent, benchExpPercent
CATCH_UP_PER_LEVEL, CATCH_UP_MAX = {LITTLE: 20, JUNIOR: 20, CLASSIC: 0}, 400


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
        self.assertLess(level, 10)
        self.assertEqual(gain, self.expected(LITTLE, fought, level, 25))
        self.assertGreater(gain, self.expected(LITTLE, fought, level, level))

    def test_no_extra_experience_at_or_above_the_target(self):
        level = self.g.party()[0].level
        self.collection(*[(SPEAROW, level)] * 5)
        gain, fought, level = self.battle_gain(LITTLE)
        self.assertEqual(gain, self.expected(LITTLE, fought, level, level))

    def test_one_high_level_pokemon_does_not_set_the_target(self):
        self.collection((ZAPDOS, 50), *[(SPEAROW, 10)] * 5)
        gain, fought, level = self.battle_gain(LITTLE)
        target = (50 + 10 * 5) // 6                            # 16, not 50
        self.assertEqual(gain, self.expected(LITTLE, fought, level, target))

    def test_junior_catches_up_too(self):
        self.collection(*[(SPEAROW, 25)] * 6)
        gain, fought, level = self.battle_gain(JUNIOR)
        self.assertEqual(gain, self.expected(JUNIOR, fought, level, 25))

    def test_classic_has_no_catch_up(self):
        self.collection(*[(SPEAROW, 25)] * 6)
        gain, fought, level = self.battle_gain(CLASSIC)
        self.assertTrue(fought)
        self.assertEqual(gain, self.expected(CLASSIC, True, level, level))


if __name__ == "__main__":
    unittest.main()
