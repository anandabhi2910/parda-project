"""Choose the threshold on dev + hard only (never on final)."""
from parda.engine import Engine
from bench.run import load,score
rows=load("dev")+load("hard")
for th in(.5,.35,.25,.2,.15,.1,.07,.05,.03):
    e=Engine(threshold=th); m,_=score(rows,[e.detect(r["text"]) for r in rows]); h,_=score(load("hard"),[e.detect(r["text"]) for r in load("hard")])
    print(f"th {th:4} dev+hard leaking {m['messages_leaking']:.1%} overhide {m['ordinary_text_hidden']:.1%} | hard leaking {h['messages_leaking']:.1%} overhide {h['ordinary_text_hidden']:.1%}")
