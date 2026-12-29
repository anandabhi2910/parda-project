"""Compare detectors. Scoring ignores label names: it only asks whether private text got hidden."""
import argparse,json,random,re,time,statistics as st
from collections import defaultdict
KEEP=["PERSON","LOCATION","PHONE_NUMBER","EMAIL_ADDRESS","CREDIT_CARD","IN_AADHAAR","IN_PAN"]
def load(n): return [json.loads(l) for l in open(f"data/{n}.jsonl",encoding="utf8")]
def presidio(tuned):
    from presidio_analyzer import AnalyzerEngine,Pattern,PatternRecognizer
    from presidio_analyzer.predefined_recognizers import InAadhaarRecognizer,InPanRecognizer,PhoneRecognizer
    from presidio_analyzer.context_aware_enhancers import LemmaContextAwareEnhancer as Ctx
    a=AnalyzerEngine(context_aware_enhancer=Ctx(context_suffix_count=5)) if tuned else AnalyzerEngine(); keep=list(KEEP)
    if tuned:   # what a competent engineer would add from the docs in an afternoon
        a.registry.remove_recognizer("PhoneRecognizer"); a.registry.add_recognizer(PhoneRecognizer(supported_regions=["IN"]))
        a.registry.add_recognizer(InAadhaarRecognizer()); a.registry.add_recognizer(InPanRecognizer())
        for n,rx,ctx in(("IN_IFSC",r"\b[A-Za-z]{4}0[A-Za-z0-9]{6}\b",[]),("IN_UPI",r"\b[\w.-]{2,}@[A-Za-z]{2,}\b(?!\.)",[])):
            a.registry.add_recognizer(PatternRecognizer(n,patterns=[Pattern(n,rx,.6)],context=ctx)); keep.append(n)
        a.registry.add_recognizer(PatternRecognizer("IN_ACCOUNT",patterns=[Pattern("acc",r"\b\d{9,18}\b",.1)],context=["account","a/c","khata","khate","acc","ifsc"])); keep.append("IN_ACCOUNT")
    keep=[k for k in keep if k in a.get_supported_entities()]
    th=.35
    return lambda t:[(r.start,r.end,r.entity_type) for r in a.analyze(t,language="en",entities=keep,score_threshold=th)]
def spacy_rules():
    import spacy; from parda import rules
    n=spacy.load("en_core_web_lg")
    return lambda t: rules.find(t)+[(e.start_char,e.end_char,e.label_) for e in n(t).ents if e.label_ in("PERSON","GPE","LOC","FAC")]
def rules_only():
    from parda import rules; return rules.find
def parda(): 
    from parda.engine import Engine; return Engine().detect
def gliner():
    from gliner import GLiNER
    m=GLiNER.from_pretrained("urchade/gliner_multi_pii-v1"); L=["person","address","phone number","email","aadhaar number","pan number","bank account number","ifsc code","credit card number","upi id","date of birth"]
    return lambda t:[(e["start"],e["end"],e["label"]) for e in m.predict_entities(t,L,threshold=.4)]
def score(rows,preds):
    per=defaultdict(lambda:[0,0]); msg=[];over=0;plain=0;clean_neg=[0,0];leaks=[]
    for r,p in zip(rows,preds):
        t=r["text"]; hid=[False]*len(t); gold=[False]*len(t)
        for s,e,_ in p:
            for i in range(s,e): hid[i]=True
        ok=True
        for s,e,l in r["spans"]:
            for i in range(s,e): gold[i]=True
            full=all(hid[i] or not t[i].isalnum() for i in range(s,e))
            per[l][0]+=full; per[l][1]+=1; ok&=full
            if not full: leaks.append((l,t[s:e],t))
        if r["spans"]: msg.append(ok)
        o=sum(hid[i] and not gold[i] and t[i].isalnum() for i in range(len(t)))
        over+=o; plain+=sum(not gold[i] and t[i].isalnum() for i in range(len(t)))
        if not r["spans"]: clean_neg[0]+=o>0; clean_neg[1]+=1
    h=sum(v[0] for v in per.values()); n=sum(v[1] for v in per.values())
    rnd=random.Random(0); bs=sorted(sum(rnd.choices(msg,k=len(msg)))/len(msg) for _ in range(2000))
    return {"entities_hidden":h/n,"messages_leaking":1-sum(msg)/len(msg),"leaking_ci95":[1-bs[1950],1-bs[50]],
            "ordinary_text_hidden":over/plain,"harmless_messages_touched":clean_neg,"per_type":{k:v for k,v in sorted(per.items())}},leaks
SYS={"presidio_default":lambda:presidio(False),"presidio_india":lambda:presidio(True),"our_rules_only":rules_only,"our_rules+spacy_lg":spacy_rules,"parda":parda,"gliner":gliner}
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("--sets",default="test,hard"); a.add_argument("--systems",default="presidio_default,presidio_india,our_rules_only,our_rules+spacy_lg,parda"); a.add_argument("--show",action="store_true"); a.add_argument("--out",default="results/benchmark.json"); a=a.parse_args()
    res={}
    for s in a.systems.split(","):
        f=SYS[s](); [f("warm up Ramesh 9876543210") for _ in range(5)]; res[s]={}
        for d in a.sets.split(","):
            rows=load(d);P=[];T=[]
            for r in rows: q=time.perf_counter(); P.append(f(r["text"])); T.append((time.perf_counter()-q)*1e3)
            m,lk=score(rows,P); T.sort(); m["ms_p50"]=T[len(T)//2]; m["ms_p95"]=T[int(len(T)*.95)]; res[s][d]=m
            print(f"{s:20}{d:5} hidden {m['entities_hidden']:.1%} | msgs leaking {m['messages_leaking']:.1%} [{m['leaking_ci95'][0]:.0%}-{m['leaking_ci95'][1]:.0%}] | ordinary text hidden {m['ordinary_text_hidden']:.1%} | harmless touched {m['harmless_messages_touched']} | p50 {m['ms_p50']:.2f} p95 {m['ms_p95']:.2f} ms")
            print("     "," ".join(f"{k}:{v[0]}/{v[1]}" for k,v in m["per_type"].items()))
            if a.show and s=="parda":
                for l in lk[:25]: print("   LEAK",l)
                for r,p in list(zip(rows,P)):
                    x=[r["text"][q[0]:q[1]] for q in p if not any(q[0]<g[1] and g[0]<q[1] for g in r["spans"])]
                    if x: print("   OVER",x,"|",r["text"])
    json.dump(res,open(a.out,"w"),indent=1)
