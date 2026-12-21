import argparse
import csv
import json
import shutil
import urllib.request
import zipfile
from pathlib import Path
from gensim.models import KeyedVectors
from preprocessing import prepare
from train import train

ROOT = Path(__file__).resolve().parent
URL = "https://vectors.nlpl.eu/repository/20/180.zip"
TARGETS = ["день_NOUN", "ночь_NOUN", "семантика_NOUN", "студент_NOUN", "студент_ADJ"]

def pretrained(archive, models):
    path = models / "nkry.bin"
    if not path.exists():
        archive = Path(archive)
        if not archive.exists():
            print("Скачивание модели НКРЯ (около 463 МиБ)...", flush=True)
            temp = archive.with_suffix(".part")
            urllib.request.urlretrieve(URL, temp)
            temp.replace(archive)
        with zipfile.ZipFile(archive) as z, z.open("model.bin") as source:
            with path.with_suffix(".part").open("wb") as target:
                shutil.copyfileobj(source, target)
        path.with_suffix(".part").replace(path)
    return KeyedVectors.load_word2vec_format(str(path), binary=True)

def neighbors(model, words):
    return {word: [(n, float(s)) for n, s in model.most_similar(word, topn=min(10, len(model)-1))]
            if word in model and len(model) > 1 else [] for word in words}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--text", type=Path, default=ROOT/"texts"/"ru.txt")
    p.add_argument("--archive", type=Path, default=ROOT/"models"/"180.zip")
    a = p.parse_args()
    out, models = ROOT/"results", ROOT/"models"
    out.mkdir(exist_ok=True); models.mkdir(exist_ok=True)
    sentences = prepare(a.text.read_text(encoding="utf-8-sig"))
    processed = "\n".join(" ".join(s) for s in sentences)
    (out/"processed.txt").write_text(processed, encoding="utf-8")
    print(processed, flush=True)
    trained = train(sentences, models)
    anchors = trained["cbow"].index_to_key[:5]
    result = {"sentences": len(sentences), "tokens": sum(map(len, sentences)), "models": {}}
    for name, model in trained.items():
        result["models"][name] = {"dimension": model.vector_size, "vocabulary": len(model),
                                  "neighbors": neighbors(model, anchors)}
    nkry = pretrained(a.archive, models)
    result["models"]["nkry"] = {"dimension": nkry.vector_size, "vocabulary": len(nkry),
                               "neighbors": neighbors(nkry, TARGETS)}
    (out/"summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = []
    for name, info in result["models"].items():
        for target, near in info["neighbors"].items():
            rows.extend([[name, target, i, word, score] for i, (word, score) in enumerate(near, 1)] or [[name, target, "", "нет в словаре", ""]])
    with (out/"neighbors.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f); writer.writerow(["model", "target", "rank", "word", "cosine"]); writer.writerows(rows)
    lines = ["# Результаты РГР №4, часть 1", "", f"Предложения: {result['sentences']}, токены после обработки: {result['tokens']}.", ""]
    for name, info in result["models"].items():
        lines += [f"## {name}", f"Размерность: {info['dimension']}; словарь: {info['vocabulary']}.", ""]
        for word, near in info["neighbors"].items():
            lines += [f"- {word}: " + (", ".join(f"{n} ({s:.4f})" for n,s in near) or "нет в словаре")]
        lines += [""]
    (out/"RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
