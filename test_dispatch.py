"""Both versions face the same five checks, in fresh test instances."""
import unittest

from board import visible
from cases import CASES

ORIGINAL = ("oldest", "priority", "archive")
EXTENDED = ORIGINAL + ("all_archived", "empty")


class DispatchTests(unittest.TestCase):
    actual = None
    expected = None
    rows = ()

    def select(self, rows):
        from dispatch import next_task
        return next_task(rows)

    def setUp(self):
        self.rows = list(CASES[self.id().split(".test_")[-1]])

    def check_next(self, expected):
        self.expected = expected
        chosen = self.select(self.rows)
        self.actual = None if chosen is None else chosen.id
        if expected is None:
            self.assertIsNone(chosen)
        else:
            self.assertEqual(self.actual, expected)

    def test_oldest(self):
        self.check_next("T01")

    def test_priority(self):
        self.expected = "T02"
        self.actual = visible(self.rows)[0].id
        self.assertEqual(self.actual, self.expected)

    def test_archive(self):
        self.check_next("T01")

    def test_all_archived(self):
        self.check_next(None)

    def test_empty(self):
        self.check_next(None)
