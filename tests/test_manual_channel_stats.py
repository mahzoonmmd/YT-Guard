import unittest
from unittest.mock import patch

from ytguard.channel_stats import parse_manual_list


class ManualChannelStatsTests(unittest.TestCase):
    @patch("ytguard.channel_stats.time.time", return_value=1700000000.0)
    def test_invalid_numeric_cell_does_not_discard_other_fields_or_lines(self, clock):
        videos = parse_manual_list(
            "first | NaN | 90 | 2\n"
            "second | ۱٬۲۰۰ | -Infinity | 1\n"
            "third | 25 | 30 | 1e999"
        )
        self.assertEqual([v["views"] for v in videos], [0, 1200, 25])
        self.assertEqual([v["duration"] for v in videos], [90, 0, 30])
        self.assertEqual([v["published"] for v in videos],
                         [clock.return_value - 2 * 86400, clock.return_value - 86400, 0])

    def test_nonfinite_or_overflowed_age_behaves_like_an_unknown_date(self):
        for age in ("nan", "inf", "1e308"):
            with self.subTest(age=age):
                row, = parse_manual_list(f"sample | 15 | 60 | {age}")
                self.assertEqual(row["published"], 0)
                self.assertEqual(row["views"], 15)
