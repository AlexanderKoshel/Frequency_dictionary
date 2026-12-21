import unittest
from vectors import grams, binary, cosine, tfidf

class VectorTest(unittest.TestCase):
    def test_counts(self):
        a, b = grams(["x", "x", "y"]), grams(["x", "z"])
        self.assertEqual(binary(a)[("x",)], 1)
        self.assertEqual((a & b)[("x",)], 1)
        self.assertAlmostEqual(cosine(a, b), 2 / (10 ** .5))
        self.assertEqual(grams(["x", "y", "x"], 2)[("x", "y")], 1)
        self.assertGreater(tfidf([a, b])[0][("y",)], 1)
        self.assertIsNone(cosine({}, a))

if __name__ == "__main__":
    unittest.main()
