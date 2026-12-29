"""Small sequence model (CRF) that finds NAME and ADDRESS in Hinglish text."""
import re, random, pycrfsuite
from functools import lru_cache
from wordfreq import zipf_frequency
TOK=re.compile(r"[\w\u0900-\u097F]+|[^\w\s]")
LABELS={"NAME","ADDRESS"}
def tokens(t): return [(m.start(),m.end(),m.group()) for m in TOK.finditer(t)]
def shape(w): return re.sub(r"(.)\1+",r"\1",re.sub(r"\d","9",re.sub(r"[a-z]","x",re.sub(r"[A-Z]","X",w))))
@lru_cache(50000)
def common(w):
    """How common a word is in English (0-7). An uncommon word is more likely to be a name."""
    return int(zipf_frequency(w,"en"))
def features(toks,drop=0,rnd=random):
    ws=[t[2] for t in toks]; lo=[w.lower() for w in ws]; n=len(ws); out=[]
    # In an all-lowercase or ALL-CAPS message, capital letters carry no information.
    letters="".join(w for w in ws if w.isalpha()); mixed=letters!=letters.lower() and letters!=letters.upper()
    for i in range(n):
        w,l=ws[i],lo[i]
        f=["b","w="+l,"sh="+shape(w),"mixed=%d"%mixed,"p2="+l[:2],"p3="+l[:3],"s2="+l[-2:],"s3="+l[-3:],"s4="+l[-4:],"first=%d"%(i==0),"len=%d"%min(len(l),9)]
        if w[:1].isupper(): f.append("cap%d%d"%(i==0,mixed))
        for k in(-3,-2,-1,1,2,3):
            j=i+k
            if 0<=j<n:
                f.append("w%+d=%s"%(k,lo[j]))
                if abs(k)<3: f+=["sh%+d=%s"%(k,shape(ws[j]))]
            elif abs(k)==1: f.append("edge%+d"%k)
        f.append("freq=%d"%common(l))
        if 0<i: f.append("freq-1=%d"%common(lo[i-1]))
        if i<n-1: f.append("freq+1=%d"%common(lo[i+1]))
        if 0<i: f.append("w-1w="+lo[i-1]+"|"+l)
        if 0<i<n-1: f.append("ctx="+lo[i-1]+"|"+lo[i+1])
        if i>1: f.append("pp="+lo[i-2]+"|"+lo[i-1])
        if i<n-2: f.append("nn="+lo[i+1]+"|"+lo[i+2])
        # Training only: hide the word itself sometimes, so the model learns to use context.
        if drop and rnd.random()<drop: f=[x for x in f if x[:2] not in('w=','p2','p3','s2','s3','s4') and not x.startswith('w-1w')]
        out.append(f)
    return out
def bio(toks,spans):
    y=["O"]*len(toks)
    for s,e,l in spans:
        if l not in LABELS: continue
        first=True
        for i,(a,b,_) in enumerate(toks):
            if a>=s and b<=e: y[i]=("B-" if first else "I-")+l; first=False
    return y
def train(rows,path,c1=.3,c2=.05,it=100,drop=.25):
    rnd=random.Random(0)
    tr=pycrfsuite.Trainer(verbose=False)
    for r in rows:
        t=tokens(r["text"]); tr.append(features(t,drop,rnd),bio(t,r["spans"]))
    tr.set_params({"c1":c1,"c2":c2,"max_iterations":it,"feature.possible_transitions":True}); tr.train(path)
class Ner:
    def __init__(self,path,threshold=.5):
        self.tagger=pycrfsuite.Tagger(); self.tagger.open(path); self.th=threshold
    def find(self,text):
        """Mark a token when its total probability of being private passes the threshold.
        A lower threshold leaks less but hides more ordinary words."""
        toks=tokens(text)
        if not toks: return []
        self.tagger.set(features(toks)); labs=set(self.tagger.labels()); out=[];cur=None
        for i,(s,e,_) in enumerate(toks):
            p={l:sum(self.tagger.marginal(t+l,i) for t in("B-","I-") if t+l in labs) for l in LABELS}
            l=max(p,key=p.get)
            if sum(p.values())<self.th: cur=None; continue
            starts=self.tagger.marginal("B-"+l,i)>.5
            if cur and cur[2]==l and not starts: cur[1]=e
            else: cur=[s,e,l]; out.append(cur)
        merged=[]
        for x in out:   # join address pieces split by a word or two ("... ke paas, ...")
            if merged and x[2]==merged[-1][2]=="ADDRESS" and len(TOK.findall(text[merged[-1][1]:x[0]]))<=2: merged[-1][1]=x[1]
            else: merged.append(x)
        return [tuple(x) for x in merged if re.search(r"[^\W_]",text[x[0]:x[1]])]
