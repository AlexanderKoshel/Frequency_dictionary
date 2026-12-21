import argparse
import math
import json
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from seqeval.metrics import precision_score, recall_score, f1_score
from transformers import (AutoTokenizer, AutoModelForSequenceClassification, AutoModelForTokenClassification,
                          DataCollatorWithPadding, DataCollatorForTokenClassification,
                          Trainer, TrainingArguments, set_seed)
from dataset import load_data

ROOT = Path(__file__).resolve().parent
BASE = "cointegrated/rubert-tiny2"

def train(task, base, epochs, threads):
    set_seed(42)
    torch.set_num_threads(threads)
    tokenizer = AutoTokenizer.from_pretrained(base, use_fast=True)
    data, labels = load_data(task, tokenizer)
    model_cls = AutoModelForSequenceClassification if task == "classify" else AutoModelForTokenClassification
    model = model_cls.from_pretrained(base, num_labels=len(labels), id2label=dict(enumerate(labels)),
                                      label2id={x:i for i,x in enumerate(labels)})
    def metrics(pred):
        predicted = np.argmax(pred.predictions, axis=-1)
        actual = pred.label_ids
        if task == "classify":
            p,r,f,_ = precision_recall_fscore_support(actual,predicted,average="macro",zero_division=0)
            return dict(accuracy=accuracy_score(actual,predicted),precision=p,recall=r,f1=f)
        refs = [[labels[t] for t in row if t != -100] for row in actual]
        hyps = [[labels[p] for p,t in zip(prow,trow) if t != -100] for prow,trow in zip(predicted,actual)]
        return dict(precision=precision_score(refs,hyps,zero_division=0),recall=recall_score(refs,hyps,zero_division=0),
                    f1=f1_score(refs,hyps,zero_division=0))
    model_dir = ROOT/"models"/task
    args = TrainingArguments(output_dir=str(ROOT/"checkpoints"/task), num_train_epochs=epochs,
        learning_rate=5e-5, per_device_train_batch_size=8, per_device_eval_batch_size=8,
        warmup_steps=math.ceil(0.1*epochs*math.ceil(len(data["train"])/8)), lr_scheduler_type="linear", eval_strategy="epoch", save_strategy="no",
        seed=42, logging_strategy="epoch", report_to="none", use_cpu=not torch.cuda.is_available(),
        dataloader_pin_memory=False)
    collator = DataCollatorWithPadding(tokenizer) if task=="classify" else DataCollatorForTokenClassification(tokenizer)
    trainer = Trainer(model=model,args=args,train_dataset=data["train"],eval_dataset=data["validation"],
                      data_collator=collator,compute_metrics=metrics,processing_class=tokenizer)
    trainer.train()
    prediction = trainer.predict(data["test"])
    trainer.save_model(str(model_dir)); tokenizer.save_pretrained(model_dir)
    result = {"model": BASE if Path(base).is_dir() else base,"task":task,"epochs":epochs,
              "sizes":{k:len(v) for k,v in data.items()},"metrics":prediction.metrics,
              "validation_history":[x for x in trainer.state.log_history if "eval_loss" in x],
              "train_history":[x for x in trainer.state.log_history if "loss" in x]}
    if task=="classify":
        result["confusion_matrix"] = confusion_matrix(prediction.label_ids,np.argmax(prediction.predictions,axis=-1),labels=list(range(len(labels)))).tolist()
    out = ROOT/"results"; out.mkdir(exist_ok=True)
    (out/f"{task}.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("task",choices=["classify","ner"])
    p.add_argument("--base",default=BASE)
    p.add_argument("--epochs",type=int)
    p.add_argument("--threads",type=int,default=4)
    a=p.parse_args(); train(a.task,a.base,a.epochs if a.epochs is not None else (30 if a.task=="ner" else 5),a.threads)

if __name__=="__main__":
    main()
