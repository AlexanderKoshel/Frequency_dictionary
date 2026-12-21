from gensim.models import Word2Vec

def train(sentences, directory):
    models = {}
    for name, size, sg in (("cbow", 500, 0), ("skipgram", 300, 1)):
        model = Word2Vec(sentences=sentences, vector_size=size, window=10, min_count=2,
                         sg=sg, workers=1, seed=42, epochs=15)
        model.save(str(directory / f"{name}.model"))
        models[name] = model.wv
    return models
