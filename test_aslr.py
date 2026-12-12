import unittest

from aslr import adjust_for_stationary_leg


class AslrScoringTests(unittest.TestCase):
    def test_non_neutral_stationary_leg_caps_score_at_one(self):
        """Confirm a manually reviewed non-neutral leg caps the proxy."""
        self.assertEqual(adjust_for_stationary_leg(2, False), 1)

    def test_neutral_or_unverified_leg_keeps_landmark_proxy(self):
        """Confirm neutrality or missing review does not alter the proxy."""
        self.assertEqual(adjust_for_stationary_leg(2, True), 2)
        self.assertEqual(adjust_for_stationary_leg(2, None), 2)


if __name__ == '__main__':
    unittest.main()
