import re
from functools import lru_cache
from nltk.corpus import stopwords
from pymorphy3 import MorphAnalyzer

POS = {"NOUN":"NOUN", "ADJF":"ADJ", "ADJS":"ADJ", "COMP":"ADJ", "VERB":"VERB",
       "INFN":"VERB", "PRTF":"VERB", "PRTS":"VERB", "GRND":"VERB", "NUMR":"NUM",
       "ADVB":"ADV", "NPRO":"PRON", "PRED":"ADV", "PREP":"ADP", "CONJ":"CCONJ", "PRCL":"PART", "INTJ":"INTJ"}

def prepare(text):
    morph = MorphAnalyzer()
    stops = set(stopwords.words("russian"))
    @lru_cache(maxsize=None)
    def parse(word):
        item = morph.parse(word)[0]
        if word in stops or item.normal_form in stops:
            return None
        pos = "PROPN" if any(x in item.tag for x in ("Name", "Surn", "Patr", "Geox", "Orgn", "Trad")) else POS.get(item.tag.POS, "X")
        return f"{item.normal_form.lower()}_{pos}"
    sentences = []
    for sentence in re.split(r"[.!?\n]+", text.lower().replace("\u0301", "")):
        words = re.findall(r"[а-яё]+(?:-[а-яё]+)*", sentence)
        tags = [tag for w in words if (tag := parse(w))]
        if tags:
            sentences.append(tags)
    return sentences
