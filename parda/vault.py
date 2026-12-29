"""Private label -> real value table. Encrypted on disk, separate per tenant and chat, and expiring."""
import re, sqlite3, threading, time
from cryptography.fernet import Fernet
LABEL=re.compile(r"\[([A-Z]+_\d+)\]")
class Vault:
    def __init__(self,path=":memory:",key=None,ttl=3600):
        self.f=Fernet(key or Fernet.generate_key()); self.ttl=ttl; self.lock=threading.RLock()
        self.db=sqlite3.connect(path,check_same_thread=False)
        self.db.execute("pragma secure_delete=on")
        self.db.execute("create table if not exists v(tenant text,chat text,label text,secret blob,exp real,primary key(tenant,chat,label))")
    def table(self,tenant,chat):
        with self.lock:
            rows=self.db.execute("select label,secret from v where tenant=? and chat=? and exp>?",(tenant,chat,time.time())).fetchall()
        return {l:self.f.decrypt(s).decode() for l,s in rows}
    def mask(self,tenant,chat,text,spans):
        """Replace spans with labels. The same value in the same chat always gets the same label."""
        with self.lock:
            self.purge(); known=self.table(tenant,chat); back={(l.rsplit("_",1)[0],v):l for l,v in known.items()}
            used=set(LABEL.findall(text))   # never reuse a label the user happened to type
            out=[];pos=0;exp=time.time()+self.ttl
            for s,e,kind in spans:
                val=text[s:e]; lab=back.get((kind,val))
                if not lab:
                    n=1
                    while f"{kind}_{n}" in known or f"{kind}_{n}" in used: n+=1
                    lab=f"{kind}_{n}"; known[lab]=val; back[kind,val]=lab
                    self.db.execute("insert or replace into v values(?,?,?,?,?)",(tenant,chat,lab,self.f.encrypt(val.encode()),exp))
                out+=[text[pos:s],f"[{lab}]"]; pos=e
            self.db.execute("update v set exp=? where tenant=? and chat=?",(exp,tenant,chat)); self.db.commit()
            return "".join(out)+text[pos:]
    def unmask(self,tenant,chat,text):
        """Returns (restored text, labels that this chat does not have)."""
        t=self.table(tenant,chat); missing=[]
        def sub(m):
            if m[1] in t: return t[m[1]]
            missing.append(m[1]); return m[0]
        return LABEL.sub(sub,text),missing
    def forget(self,tenant,chat):
        with self.lock: self.db.execute("delete from v where tenant=? and chat=?",(tenant,chat)); self.db.commit()
    def purge(self): self.db.execute("delete from v where exp<=?",(time.time(),))
