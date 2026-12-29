"""HTTP gateway. The bank's app calls this instead of calling the LLM directly.

PARDA_KEYS       "bankA:secret1,bankB:secret2"   (required)
PARDA_VAULT_KEY  Fernet key, so the vault survives a restart
PARDA_LLM_URL / PARDA_LLM_KEY / PARDA_LLM_MODEL  any OpenAI-compatible chat endpoint
Without PARDA_LLM_URL a built-in fake LLM answers, for demos and tests."""
import hmac, os, re
import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from .engine import Engine
from .vault import Vault
SYSTEM=("You are a customer-support assistant. Personal details are replaced by labels such as [NAME_1]. "
        "Copy labels exactly when you need them. Never invent labels or guess the hidden values.")
class Msg(BaseModel):
    chat_id: str=Field(min_length=1,max_length=128)
    text: str=Field(max_length=8000)
class Chat(Msg): show_masked: bool=False
def fake_llm(messages):
    labels=re.findall(r"\[NAME_\d+\]",messages[-1]["content"])
    return f"Dear {labels[0] if labels else 'customer'}, we have received your request and will check it."
def http_llm(messages):
    r=httpx.post(os.environ["PARDA_LLM_URL"],timeout=60,headers={"Authorization":"Bearer "+os.environ.get("PARDA_LLM_KEY","")},
                 json={"model":os.environ.get("PARDA_LLM_MODEL",""),"messages":messages})
    r.raise_for_status(); return r.json()["choices"][0]["message"]["content"]
def create_app(engine=None,vault=None,llm=None,keys=None):
    engine=engine or Engine(); vault=vault or Vault(os.environ.get("PARDA_DB",":memory:"),os.environ.get("PARDA_VAULT_KEY"))
    llm=llm or (http_llm if os.environ.get("PARDA_LLM_URL") else fake_llm)
    keys=keys or dict(p.split(":",1) for p in os.environ.get("PARDA_KEYS","").split(",") if ":" in p)
    if not keys: raise RuntimeError("Set PARDA_KEYS, for example PARDA_KEYS=bankA:some-long-secret")
    app=FastAPI(title="Parda")
    def tenant(x_api_key:str=Header()):
        for t,k in keys.items():
            if hmac.compare_digest(k.encode(),x_api_key.encode()): return t
        raise HTTPException(401,"Unknown API key")
    def mask(t,m):
        # Fail closed: if detection breaks, nothing is sent onwards. The error never contains the text.
        try: return vault.mask(t,m.chat_id,m.text,engine.detect(m.text))
        except Exception: raise HTTPException(503,"Masking failed; message was not forwarded") from None
    @app.get("/health")
    def health(): return {"ok":True}
    @app.post("/mask")
    def do_mask(m:Msg,t=Depends(tenant)): return {"masked":mask(t,m)}
    @app.post("/unmask")
    def do_unmask(m:Msg,t=Depends(tenant)):
        text,missing=vault.unmask(t,m.chat_id,m.text); return {"text":text,"unknown_labels":missing}
    @app.post("/chat")
    def chat(m:Chat,t=Depends(tenant)):
        safe=mask(t,m)
        try: reply=llm([{"role":"system","content":SYSTEM},{"role":"user","content":safe}])
        except Exception: raise HTTPException(502,"LLM call failed") from None
        text,missing=vault.unmask(t,m.chat_id,reply); out={"reply":text,"unknown_labels":missing}
        if m.show_masked: out["sent_to_llm"]=safe
        return out
    @app.delete("/chats/{chat_id}")
    def forget(chat_id:str,t=Depends(tenant)): vault.forget(t,chat_id); return {"forgotten":True}
    return app
