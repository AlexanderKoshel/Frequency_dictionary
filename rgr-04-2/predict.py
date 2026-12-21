import argparse
from pathlib import Path
from transformers import pipeline

def predict(task, text):
    model = Path(__file__).resolve().parent/"models"/task
    if not model.exists():
        raise SystemExit("Сначала запусти train.py "+task)
    if task=="classify":
        pipe=pipeline("text-classification",model=str(model),tokenizer=str(model),device=-1)
    else:
        pipe=pipeline("token-classification",model=str(model),tokenizer=str(model),aggregation_strategy="simple",device=-1)
    return pipe(text)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("task",choices=["classify","ner"]); p.add_argument("text")
    a=p.parse_args(); print(predict(a.task,a.text))
