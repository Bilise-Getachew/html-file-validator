import unittest

from stack import Stack


class TestStack(unittest.TestCase):
    def setUp(self):
        self.s = Stack()

    def test_starts_empty(self):
        self.assertTrue(self.s.is_empty())

    def test_push_and_peek(self):
        self.s.push("html")
        self.assertFalse(self.s.is_empty())
        # peek shouldn't remove the top item
        self.assertEqual(self.s.peek(), "html")
        self.assertEqual(self.s.peek(), "html")

    def test_pop_and_lifo_order(self):
        self.s.push("html")
        self.s.push("body")

        # last one in comes out first
        self.assertEqual(self.s.pop(), "body")
        self.assertEqual(self.s.pop(), "html")
        self.assertTrue(self.s.is_empty())

    def test_empty_errors(self):
        # popping or peeking an empty stack should fail with IndexError
        with self.assertRaises(IndexError):
            self.s.pop()

        with self.assertRaises(IndexError):
            self.s.peek()


if __name__ == "__main__":
    unittest.main()