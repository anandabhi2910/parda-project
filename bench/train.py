import json,os,time
from parda.ner import train
rows=[json.loads(l) for l in open("data/train.jsonl",encoding="utf8")]
s=time.time(); train(rows,"parda/model.crf"); print(f"trained in {time.time()-s:.0f}s, {os.path.getsize('parda/model.crf')/1e6:.2f} MB")
