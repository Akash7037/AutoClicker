import random
import unittest

from clicker.main import xp_delay, afk_delay_seconds, mob_burst_count, choose_afk_action, AFK_ACTIONS


class TestModeHelpers(unittest.TestCase):
    def test_xp_delay_range(self):
        for _ in range(100):
            d = xp_delay()
            self.assertGreaterEqual(d, 1.0)
            self.assertLessEqual(d, 1.5)

    def test_afk_delay_range(self):
        for _ in range(100):
            d = afk_delay_seconds()
            self.assertGreaterEqual(d, 300.0)
            self.assertLessEqual(d, 360.0)

    def test_mob_burst_count_range(self):
        rng = random.Random(0)
        for _ in range(100):
            n = mob_burst_count(rng)
            self.assertIn(n, (4, 5, 6))

    def test_choose_afk_action_valid(self):
        rng = random.Random(0)
        seen = {choose_afk_action(rng) for _ in range(50)}
        self.assertTrue(seen.issubset(set(AFK_ACTIONS)))
        self.assertEqual(set(AFK_ACTIONS), {"wasd", "click", "wiggle"})


if __name__ == "__main__":
    unittest.main()
