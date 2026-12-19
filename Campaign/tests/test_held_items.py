import unittest

from series import staging_rules


class HeldItemsTest(unittest.TestCase):
    def test_carried_props_follow_the_current_pose(self):
        for state in ("raised", "carried"):
            self.assertEqual(
                staging_rules.held_items({"shield": state, "hat Krustus": "Hand.R"}),
                {"shield": "Regnor", "hat Krustus": "Krustus"},
            )
        for state in ("stowed", ["set-aside", "room", [1, 2, 3]]):
            self.assertEqual(
                staging_rules.held_items({"shield": state, "hat Krustus": "Head"}), {}
            )

    def test_each_lift_and_brace_is_required_separately(self):
        def supports(extras):
            return staging_rules.held_items({"set HollowFarm extras": extras})

        for panel in ("S0-135", "S0-137"):
            self.assertEqual(supports(panel), {"Tobin": "Wulfric"})
        self.assertEqual(supports("S0-134"), {})
        self.assertEqual(
            supports("S0-136"),
            {f"{part} by {actor}": actor for part in ("Tobin lift", "Bank brace")
             for actor in ("Wulfric", "Regnor")},
        )
