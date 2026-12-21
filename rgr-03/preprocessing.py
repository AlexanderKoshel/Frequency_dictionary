import re
import unicodedata
from functools import lru_cache
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer
from pymorphy3 import MorphAnalyzer
from simplemma import lemmatize

def tokenize(text, lang):
    text = unicodedata.normalize("NFC", text.lower()).replace("\u0301", "").replace("’", "'")
    pattern = r"[а-яё]+(?:-[а-яё]+)*" if lang == "ru" else r"[a-z]+(?:[-'][a-z]+)*"
    return re.findall(pattern, text)

def normalizer(lang, mode="lemma"):
    analyzer = MorphAnalyzer() if lang == "ru" else None
    stemmer = SnowballStemmer("english") if mode == "stem" else None
    @lru_cache(maxsize=None)
    def normalize(word):
        if stemmer:
            return stemmer.stem(word)
        if analyzer:
            return analyzer.parse(word)[0].normal_form
        return lemmatize(word, lang="en")
    stops = set(stopwords.words({"ru": "russian", "en": "english"}[lang]))
    normalized_stops = {normalize(word) for word in stops}
    def process(text):
        return [lemma for word in tokenize(text, lang)
                if word not in stops and (lemma := normalize(word)) not in normalized_stops]
    return process
