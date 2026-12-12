import unittest

import numpy as np

from pushup import assessment_score, _proxy_score, _rise_peaks


class PushupProxyTests(unittest.TestCase):
    def test_startup_spike_is_not_selected_as_a_pushup_rise(self):
        """Ignore an early spike while retaining a later plausible rise."""
        rate = 100
        signal = np.zeros(400)
        signal[5] = 1000
        signal[150:201] = np.linspace(0, 200, 51)
        signal[201:251] = np.linspace(200, 0, 50)

        peaks = _rise_peaks(signal, rate)

        self.assertEqual(len(peaks), 1)
        self.assertGreater(peaks[0] / rate, 1.0)

    def test_no_complete_lift_gets_lowest_proxy_grade(self):
        """Grade an incomplete lift at the minimum proxy level."""
        score, _ = _proxy_score(30, 20, 0.9, 5, completed=False, elbow_extension=175)

        self.assertEqual(score, 1)

    def test_coordinated_lift_gets_highest_proxy_grade(self):
        """Grade a coordinated, controlled lift at the highest proxy level."""
        score, _ = _proxy_score(180, 130, 0.9, 10, completed=True, elbow_extension=170)

        self.assertEqual(score, 3)

    def test_lift_with_trunk_compensation_gets_intermediate_grade(self):
        """Use the intermediate grade when trunk control is limited."""
        score, _ = _proxy_score(180, 130, 0.9, 25, completed=True, elbow_extension=170)

        self.assertEqual(score, 2)

    def test_partial_elbow_extension_does_not_count_as_a_valid_repetition(self):
        """Reject a repetition that does not meet the elbow-extension threshold."""
        score, reason = _proxy_score(
            180, 130, 0.9, 10, completed=True, elbow_extension=155
        )

        self.assertEqual(score, 1)
        self.assertIn('elbow extension', reason)

    def test_assessment_uses_chin_level_success_before_clavicle_fallback(self):
        """Prioritize a successful standard challenge over modified performance."""
        self.assertEqual(assessment_score(3, 2), 3)
        self.assertEqual(assessment_score(2, 2), 2)
        self.assertEqual(assessment_score(1, 1), 1)

    def test_modified_success_scores_two_when_standard_attempt_fails(self):
        """Use the modified challenge score when the standard attempt fails."""
        self.assertEqual(assessment_score(1, 2), 2)


if __name__ == '__main__':
    unittest.main()
