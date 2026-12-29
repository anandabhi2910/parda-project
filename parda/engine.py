"""Combines the pattern rules with the small model and resolves overlaps."""
from pathlib import Path
from . import rules
from .ner import Ner
MODEL=Path(__file__).parent/"model.crf"
class Engine:
    def __init__(self,model=MODEL,threshold=.15): self.ner=Ner(str(model),threshold)
    def detect(self,text):
        hits=rules.find(text); taken=[False]*len(text); out=[]
        for s,e,l in hits+self.ner.find(text):      # rules first: checksums beat guesses
            # keep whatever part of the span no earlier hit has claimed
            i=s
            while i<e:
                if taken[i]: i+=1; continue
                j=i
                while j<e and not taken[j]: taken[j]=True; j+=1
                a,b=i,j
                while a<b and not text[a].isalnum() and text[a]!="+": a+=1
                while b>a and text[b-1].isspace(): b-=1
                if b>a: out.append((a,b,l))
                i=j
        return sorted(out)
