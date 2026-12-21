from collections import Counter
from math import log, sqrt

def grams(words, n=1):
    return Counter(tuple(words[i:i+n]) for i in range(len(words)-n+1))

def binary(counts):
    return {word: 1 for word in counts}

def cosine(left, right):
    denominator = sqrt(sum(x*x for x in left.values()) * sum(x*x for x in right.values()))
    return sum(value * right.get(key, 0) for key, value in left.items()) / denominator if denominator else None

def tfidf(counts):
    vocabulary = set().union(*(set(c) for c in counts))
    idf = {word: log((1 + len(counts)) / (1 + sum(word in c for c in counts))) + 1
           for word in vocabulary}
    return [{word: frequency * idf[word] for word, frequency in c.items()} for c in counts]
