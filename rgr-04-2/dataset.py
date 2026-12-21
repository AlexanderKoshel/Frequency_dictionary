import json
import re
from pathlib import Path
from datasets import Dataset, DatasetDict

ROOT = Path(__file__).resolve().parent
ENTITY = re.compile(r"\[(PER|LOC|ORG):([^\]]+)\]")
WORD = re.compile(r"\w+(?:[-’']\w+)*|[^\w\s]")
NER_LABELS = ["O", "B-PER", "I-PER", "B-LOC", "I-LOC", "B-ORG", "I-ORG"]
CLASS_LABELS = ["geography", "zoology"]

def parse_ner(line):
    words, labels, end = [], [], 0
    for m in ENTITY.finditer(line):
        outside = WORD.findall(line[end:m.start()])
        words.extend(outside); labels.extend(["O"]*len(outside))
        inside = WORD.findall(m[2])
        words.extend(inside); labels.extend([f"B-{m[1]}"] + [f"I-{m[1]}"]*(len(inside)-1))
        end = m.end()
    outside = WORD.findall(line[end:])
    words.extend(outside); labels.extend(["O"]*len(outside))
    return words, labels

def align(word_ids, labels):
    previous = None
    result = []
    for wid in word_ids:
        result.append(-100 if wid is None or wid == previous else NER_LABELS.index(labels[wid]))
        previous = wid
    return result

def load_data(task, tokenizer, max_length=128):
    splits = {s: [] for s in ("train", "validation", "test")}
    if task == "classify":
        for row in json.loads((ROOT/"dataset"/"classification.json").read_text(encoding="utf-8")):
            splits[row["split"]].append({"text": row["text"], "labels": CLASS_LABELS.index(row["label"])})
        labels = CLASS_LABELS
        def tokenize(row):
            return tokenizer(row["text"], truncation=True, max_length=max_length)
    else:
        for row in (ROOT/"dataset"/"ner_annotated.tsv").read_text(encoding="utf-8").splitlines():
            split, sentence = row.split("\t", 1)
            words, tags = parse_ner(sentence)
            splits[split].append({"tokens": words, "tags": tags})
        labels = NER_LABELS
        def tokenize(row):
            encoded = tokenizer(row["tokens"], is_split_into_words=True, truncation=True, max_length=max_length)
            encoded["labels"] = align(encoded.word_ids(), row["tags"])
            return encoded
    result = DatasetDict({s: Dataset.from_list(rows) for s, rows in splits.items()})
    remove = ["text"] if task == "classify" else ["tokens","tags"]
    return result.map(tokenize, remove_columns=remove), labels
