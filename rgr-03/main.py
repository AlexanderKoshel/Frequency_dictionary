import csv
import json
from pathlib import Path
from preprocessing import tokenize, normalizer
from vectors import grams, binary, cosine, tfidf

ROOT = Path(__file__).resolve().parent

def write_vectors(path, columns, dictionaries):
    words = sorted(set().union(*(set(d) for d in dictionaries)))
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["term", *columns])
        for word in words:
            writer.writerow([" ".join(word), *(d.get(word, 0) for d in dictionaries)])

def experiment(lang, texts, out, mode="lemma"):
    process = normalizer(lang, mode)
    tokens = [process(t) for t in texts]
    if any(not t for t in tokens):
        raise ValueError("После нормализации остался пустой текст")
    for i, words in enumerate(tokens, 1):
        (out / f"{lang}_{mode}_{i}.txt").write_text(" ".join(words), encoding="utf-8")
    tf = [grams(words) for words in tokens]
    one = [binary(c) for c in tf]
    bigrams = [grams(words, 2) for words in tokens]
    weighted = tfidf(tf)
    common = set(one[0]) & set(one[1])
    multiset = tf[0] & tf[1]
    prefix = f"{lang}_{mode}"
    write_vectors(out / f"{prefix}_words.csv", ["one_1", "one_2", "tf_1", "tf_2", "tfidf_1", "tfidf_2"], [*one, *tf, *weighted])
    write_vectors(out / f"{prefix}_bigrams.csv", ["tf_1", "tf_2"], bigrams)
    write_vectors(out / f"{prefix}_intersection.csv", ["binary", "multiset"], [{w: 1 for w in common}, multiset])
    return {"raw_tokens": [len(tokenize(t, lang)) for t in texts],
            "normalized_tokens": [len(t) for t in tokens],
            "vocabulary": len(set(tf[0]) | set(tf[1])),
            "intersection": len(common), "multiset_intersection": sum(multiset.values()),
            "tf_cosine": cosine(*tf), "bigram_cosine": cosine(*bigrams), "tfidf_cosine": cosine(*weighted)}

def main():
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    result = {}
    for lang in ("ru", "en"):
        texts = [(ROOT / "texts" / f"{lang}{i}.txt").read_text(encoding="utf-8-sig") for i in (1, 2)]
        result[f"{lang}_lemma"] = experiment(lang, texts, out)
        if lang == "en":
            result["en_stem"] = experiment(lang, texts, out, "stem")
    (out / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Результаты РГР №3", "", "Источники текстов указаны в PLAN.md. Частоты абсолютные. IDF = ln((1+N)/(1+df))+1.", "",
             "| Язык и нормализация | Слова до обработки | Слова после | Словарь | Пересечение слов | Пересечение мультимножеств | TF | 2-граммы | TF-IDF |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for key, r in result.items():
        vals = [key, str(r["raw_tokens"]), str(r["normalized_tokens"]), str(r["vocabulary"]), str(r["intersection"]), str(r["multiset_intersection"])]
        vals += [f"{r[k]:.6f}" if r[k] is not None else "не определён" for k in ("tf_cosine", "bigram_cosine", "tfidf_cosine")]
        lines.append("| " + " | ".join(vals) + " |")
    lines += ["", "Полные координаты векторов и пересечения сохранены в CSV. Бинарный вектор фиксирует наличие слова, а пересечение мультимножеств — минимум двух частот.", ""]
    (out / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
