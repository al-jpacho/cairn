"""Tests for tools/check_cla.py's rules (no network). Run: python3 tools/test_check_cla.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_cla as c  # noqa: E402


class Unsigned(unittest.TestCase):
    def test_owner_and_bots_never_sign(self):
        self.assertEqual(c.unsigned([{"login": "al-jpacho", "id": 1, "name": "o"}, {"login": "renovate[bot]", "id": 2, "name": "r"},
                                     {"login": "dependabot[bot]", "id": 3, "name": "d"}], []), [])

    def test_signed_by_id_or_name(self):
        signed = [{"name": "someone", "id": 5}, {"name": "other", "id": 6}]
        self.assertEqual(c.unsigned([{"login": "someone", "id": 5, "name": "S"}, {"login": "Other", "id": 99, "name": "O"}], signed), [])

    def test_unsigned_and_unknown_authors_are_named(self):
        got = c.unsigned([{"login": "newcomer", "id": 7, "name": "N"}, {"login": None, "id": None, "name": "Laptop User"}], [])
        self.assertEqual(got, ["Laptop User", "newcomer"])


if __name__ == "__main__":
    unittest.main()
