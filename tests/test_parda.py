import random, sqlite3, time
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient
from parda import rules
from parda.engine import Engine
from parda.vault import Vault
from parda.gateway import create_app
from bench.gen_data import make
ENG=Engine()
A,B={"X-API-Key":"key-a"},{"X-API-Key":"key-b"}
KEYS={"bankA":"key-a","bankB":"key-b"}
def client(llm=None,engine=ENG,vault=None): return TestClient(create_app(engine,vault or Vault(),llm,KEYS))
def kinds(t): return [(t[s:e],l) for s,e,l in rules.find(t)]

@pytest.mark.parametrize("text,want",[
 ("aadhaar 2345 6789 0124",[("2345 6789 0124","AADHAAR")]),
 ("pan bnzpm2501f galat",[("bnzpm2501f","PAN")]),
 ("card 4539 1488 0343 6467 block",[("4539 1488 0343 6467","CARD")]),
 ("call +91-98765-43210",[("+91-98765-43210","PHONE")]),
 ("a@b.co.in pe bhejo",[("a@b.co.in","EMAIL")]),
 ("rinku.v@okaxis pe",[("rinku.v@okaxis","UPI")]),
 ("a/c 50100234567812 ifsc HDFC0001234",[("50100234567812","ACCOUNT"),("HDFC0001234","IFSC")]),
 ("dob 14/08/1992",[("14/08/1992","DOB")]),
])
def test_rules_find(text,want): assert sorted(kinds(text))==sorted(want)
@pytest.mark.parametrize("text",["helpline 1800 266 4332","transaction id 402918273645","payment 14/08/2026 ko kiya","amount 25000 kat gaya","OTP 483920","order id 987650123456"])
def test_rules_ignore(text): assert kinds(text)==[]
def test_checksums():
    assert rules.verhoeff_ok("234567890124") and not rules.verhoeff_ok("234567890125")
    assert rules.luhn_ok("4539148803436467") and not rules.luhn_ok("4539148803436468")

def test_round_trip_is_exact():
    v=Vault()
    for i,r in enumerate(make("test",400,99)):
        m=v.mask("t",str(i),r["text"],ENG.detect(r["text"]))
        assert v.unmask("t",str(i),m)==(r["text"],[])
def test_spans_never_overlap_on_garbage():
    r=random.Random(5); alpha="ab9 @.-+/[]_1NAME\nरम😀,'"
    for _ in range(1500):
        t="".join(r.choice(alpha) for _ in range(r.randint(0,60))); p=ENG.detect(t); v=Vault() if _%50==0 else v
        assert all(a[1]<=b[0] for a,b in zip(p,p[1:])) and all(0<=s<e<=len(t) for s,e,_l in p)
def test_same_value_same_label():
    v=Vault(); t="9876543210 aur 9876543210"; assert v.mask("t","c",t,rules.find(t))=="[PHONE_1] aur [PHONE_1]"
def test_label_typed_by_user_is_not_reused():
    v=Vault(); t="[PHONE_1] 9876543210"; m=v.mask("t","c",t,rules.find(t))
    assert m=="[PHONE_1] [PHONE_2]" and v.unmask("t","c",m)[0]==t
def test_two_rameshes_stay_separate():
    v=Vault()
    for c,p in(("501","9876543210"),("502","8765432109")): v.mask("t",c,"no "+p,rules.find("no "+p))
    assert v.unmask("t","501","[PHONE_1]")[0]=="9876543210" and v.unmask("t","502","[PHONE_1]")[0]=="8765432109"
def test_expiry_and_forget():
    v=Vault(ttl=.2); v.mask("t","c","9876543210",[(0,10,"PHONE")]); time.sleep(.3); assert v.unmask("t","c","[PHONE_1]")==("[PHONE_1]",["PHONE_1"])
    v=Vault(); v.mask("t","c","9876543210",[(0,10,"PHONE")]); v.forget("t","c"); assert v.table("t","c")=={}
def test_disk_holds_no_plain_text(tmp_path):
    p=tmp_path/"v.db"; v=Vault(str(p)); v.mask("t","c","9876543210",[(0,10,"PHONE")]); v.db.close(); assert b"9876543210" not in p.read_bytes()

def test_llm_never_sees_private_text():
    seen=[]
    def llm(m): seen.append(m[-1]["content"]); return "Dear [NAME_1], noted."
    r=client(llm).post("/chat",headers=A,json={"chat_id":"1","text":"mera naam Ramesh Kumar hai, phone 9876543210"}).json()
    assert "Ramesh" not in seen[0] and "9876543210" not in seen[0] and r["reply"]=="Dear Ramesh Kumar, noted."
def test_invented_label_is_reported():
    r=client(lambda m:"Hi [NAME_9]").post("/chat",headers=A,json={"chat_id":"1","text":"hello"}).json(); assert r["unknown_labels"]==["NAME_9"]
def test_fails_closed():
    called=[]
    class Broken:
        def detect(self,t): raise ValueError(t)
    r=client(lambda m:called.append(1),Broken()).post("/chat",headers=A,json={"chat_id":"1","text":"9876543210"})
    assert r.status_code==503 and not called and "9876543210" not in r.text
def test_auth_and_tenant_isolation():
    c=client(); j={"chat_id":"1","text":"9876543210"}
    assert c.post("/mask",json=j,headers={"X-API-Key":"bad"}).status_code==401 and c.post("/mask",json=j).status_code==422
    c.post("/mask",json=j,headers=A)
    assert c.post("/unmask",json={"chat_id":"1","text":"[PHONE_1]"},headers=B).json()["text"]=="[PHONE_1]"
    assert c.post("/unmask",json={"chat_id":"1","text":"[PHONE_1]"},headers=A).json()["text"]=="9876543210"
def test_no_mixups_under_load():
    c=client(lambda m:"Aapka number [PHONE_1] hai")
    def one(i):
        p=str(9000000000+i); return c.post("/chat",headers=A,json={"chat_id":str(i),"text":"mera number "+p}).json()["reply"]==f"Aapka number {p} hai"
    with ThreadPoolExecutor(16) as ex: assert all(ex.map(one,range(400)))
