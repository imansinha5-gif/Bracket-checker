import time
import unittest

from bracket_checker import Stack, check, is_balanced, steps


class TestStack(unittest.TestCase):
    def test_lifo_order(self):
        s = Stack()
        for x in (1, 2, 3):
            s.push(x)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])

    def test_empty_errors(self):
        s = Stack()
        with self.assertRaises(IndexError):
            s.pop()
        with self.assertRaises(IndexError):
            s.peek()


class TestBalanced(unittest.TestCase):
    def test_balanced_cases(self):
        for text in ["", "()", "[]", "{}", "({[]})", "()[]{}", "{[()()]}", "a(b)c[d]{e}", "no brackets"]:
            with self.subTest(text=text):
                self.assertTrue(is_balanced(text))

    def test_unbalanced_cases(self):
        for text in ["(", ")", "(]", "([)]", "{[}", "((()", "())", "}{", "{[(])}"]:
            with self.subTest(text=text):
                self.assertFalse(is_balanced(text))


class TestErrorReporting(unittest.TestCase):
    def test_unexpected_closer(self):
        r = check("())")
        self.assertEqual((r.balanced, r.index, r.char), (False, 2, ")"))

    def test_mismatch(self):
        r = check("(]")
        self.assertEqual((r.index, r.char), (1, "]"))
        self.assertIn("closes '('", r.reason)

    def test_unclosed_reports_opening_position(self):
        r = check("a((b)")
        self.assertEqual((r.index, r.char), (1, "("))

    def test_result_is_truthy_when_balanced(self):
        self.assertTrue(check("()"))
        self.assertFalse(check("("))


class TestCustomPairs(unittest.TestCase):
    def test_angle_brackets(self):
        pairs = {")": "(", ">": "<"}
        self.assertTrue(is_balanced("<(a)>", pairs))
        self.assertFalse(is_balanced("<(>)", pairs))


class TestSteps(unittest.TestCase):
    def test_final_step_matches_check(self):
        for text in ["", "({[]})", "([)]", "())", "((x)", "a(b)c", "}{"]:
            with self.subTest(text=text):
                last = steps(text)[-1].action
                self.assertEqual(last == "done", check(text).balanced)

    def test_push_pop_sequence(self):
        actions = [s.action for s in steps("{[]}")]
        self.assertEqual(actions, ["start", "push", "push", "pop", "pop", "done"])

    def test_non_brackets_are_skipped(self):
        self.assertEqual(steps("a")[1].action, "skip")


class TestPerformance(unittest.TestCase):
    def test_large_input_is_fast(self):
        text = "({[" * 166_666 + "]})" * 166_666
        start = time.perf_counter()
        self.assertTrue(is_balanced(text))
        self.assertLess(time.perf_counter() - start, 5)


if __name__ == "__main__":
    unittest.main()
