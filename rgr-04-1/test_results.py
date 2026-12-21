import json
import unittest
from pathlib import Path

class EmbeddingResultsTest(unittest.TestCase):
    def test_parameters_and_neighbors(self):
        r = json.loads((Path(__file__).parent/"results"/"summary.json").read_text(encoding="utf-8"))
        m = r["models"]
        self.assertEqual(m["cbow"]["dimension"], 500)
        self.assertEqual(m["skipgram"]["dimension"], 300)
        self.assertEqual(m["cbow"]["vocabulary"], m["skipgram"]["vocabulary"])
        self.assertEqual(len(m["nkry"]["neighbors"]), 5)
        for word, neighbors in m["nkry"]["neighbors"].items():
            if word == "студент_ADJ":
                self.assertEqual(neighbors, [])
            else:
                self.assertEqual(len(neighbors), 10)
                self.assertTrue(all(-1 <= score <= 1 for _,score in neighbors))

if __name__ == "__main__":
    unittest.main()
