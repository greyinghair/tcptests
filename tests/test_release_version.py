import unittest
from datetime import date

from scripts.release_version import allocate_tag, parse_tag


class CalendarReleaseTests(unittest.TestCase):
    def test_first_release_ignores_legacy_tags(self):
        self.assertEqual(
            allocate_tag("new", {"v0.0.3": "old"}, date(2027, 1, 2)),
            "v2027.01.02",
        )

    def test_multiple_releases_same_day_increment_numerically(self):
        tags = {
            "v2026.12.29": "old",
            "v2026.12.29.2": "another",
            "v2026.12.29.10": "later",
            "v2026.12.28.99": "yesterday",
            "v2026.12.29.01": "noncanonical",
        }
        self.assertEqual(
            allocate_tag("new", tags, date(2026, 12, 29)), "v2026.12.29.11"
        )

    def test_same_commit_reuses_tag_across_days(self):
        tags = {"v2026.12.29.2": "same", "v2027.01.01": "different"}
        self.assertEqual(allocate_tag("same", tags, date(2027, 1, 1)), "v2026.12.29.2")

    def test_invalid_calendar_values_are_ignored(self):
        for tag in ("v2026.02.29", "v2026.13.01", "v2026.12.29.1", "v2026.12.29-rc1"):
            with self.subTest(tag=tag):
                self.assertIsNone(parse_tag(tag))


if __name__ == "__main__":
    unittest.main()
