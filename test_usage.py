"""Additional checks for selection and the caller. Separate from the original five."""
import unittest

from cases import Task, T00, T01, T02
from demo import dispatch_text
from dispatch import next_task


class UsageTests(unittest.TestCase):
    def test_reversed_order(self):
        self.assertIs(next_task([T02, T01]), T01)

    def test_multiple_archived(self):
        another = Task("T03", "09:10", 3, True)
        self.assertIsNone(next_task([T00, another]))

    def test_caller_handles_no_selection(self):
        for rows in ([], [T00]):
            with self.subTest(rows=rows):
                self.assertEqual(dispatch_text(rows, next_task), "暂无可派任务")

    def test_caller_with_a_task(self):
        self.assertEqual(dispatch_text([T00, T02, T01], next_task), "下一张工单 T01")

    def test_query_does_not_reorder_the_input(self):
        rows = [T02, T00, T01]
        next_task(rows)
        self.assertEqual(rows, [T02, T00, T01])

    def test_wrong_data_is_not_silenced(self):
        with self.assertRaises(AttributeError):
            next_task([object()])
