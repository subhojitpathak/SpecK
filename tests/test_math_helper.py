"""Team Standard: Tests for math helper utilities."""

from utils.math_helper import add
import unittest


class TestMathHelper(unittest.TestCase):

    def test_add_positive_integers(self):
        self.assertEqual(add(2, 3), 2 + 3)

    def test_add_negative_integers(self):
        self.assertEqual(add(-2, -3), -2 + -3)

    def test_add_zero(self):
        self.assertEqual(add(0, 5), 0 + 5)
        self.assertEqual(add(5, 0), 5 + 0)

    def test_add_floats(self):
        self.assertEqual(add(1.5, 2.25), 1.5 + 2.25)


if __name__ == "__main__":
    unittest.main()
