import unittest
import json
from pathlib import Path
from dataset import parse_ner,align

class DatasetTest(unittest.TestCase):
    def test_classification_splits(self):
        rows=json.loads((Path(__file__).parent/"dataset"/"classification.json").read_text(encoding="utf-8"))
        sets={s:{r["text"] for r in rows if r["split"]==s} for s in ("train","validation","test")}
        self.assertFalse(sets["train"] & sets["validation"] or sets["train"] & sets["test"] or sets["test"] & sets["validation"])
        for split in sets:
            self.assertEqual(sum(r["label"]=="geography" for r in rows if r["split"]==split), sum(r["label"]=="zoology" for r in rows if r["split"]==split))

    def test_parse(self):
        words, tags = parse_ner("В [LOC:Нижнем Новгороде] жил [PER:Александр Пушкин].")
        self.assertEqual(words, ["В","Нижнем","Новгороде","жил","Александр","Пушкин","."])
        self.assertEqual(tags, ["O","B-LOC","I-LOC","O","B-PER","I-PER","O"])
        self.assertEqual(align([None,0,1,1,2,None],tags), [-100,0,3,-100,4,-100])

if __name__=="__main__":
    unittest.main()
