"""Pattern detectors for details with a fixed format. Checksums and nearby words cut false alarms."""
import re
_D=[[0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],[3,4,0,1,2,8,9,5,6,7],[4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],[6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],[8,7,6,5,9,3,2,1,0,4],[9,8,7,6,5,4,3,2,1,0]]
_P=[[0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],[8,9,1,6,0,4,3,5,2,7],[9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],[2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8]]
def verhoeff_ok(s):
    c=0
    for i,ch in enumerate(reversed(s)): c=_D[c][_P[i%8][int(ch)]]
    return c==0
def verhoeff_digit(s): return next(d for d in "0123456789" if verhoeff_ok(s+d))
def luhn_ok(s):
    t=0
    for i,ch in enumerate(reversed(s)):
        d=int(ch)*(1+i%2); t+=d-9 if d>9 else d
    return t%10==0
def luhn_digit(s): return next(d for d in "0123456789" if luhn_ok(s+d))

B,E=r"(?<![\w@])",r"(?![\w@])"
AADHAAR_W=re.compile(r"aa?dh?aa?r|uid|kyc|आधार",re.I)
ACCOUNT_W=re.compile(r"\ba/?c\b|acc(oun)?t|khat[ae]|खात|ifsc",re.I)
DOB_W=re.compile(r"\bdob\b|birth|jana?m|जन्म|born|b'?day",re.I)
REF_W=re.compile(r"(txn|transaction|utr|order|ref(erence)?|consumer|ticket|complaint|awb)\s*(id|no|number|num)?\.?\s*[:#-]?\s*$",re.I)
TOLL=re.compile(r"^(1800|1860)")
MONTH=r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
NUMW="shunya|zero|ek|do|teen|tin|char|chaar|paanch|panch|che|chhe|chhah|saat|sat|aath|aat|nau|no|one|two|three|four|five|six|seven|eight|nine|double|triple"

EMAIL=re.compile(r"(?<![\w.])[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
UPI=re.compile(r"(?<![\w.])[\w.-]{2,}@[A-Za-z][A-Za-z0-9]{1,}(?![\w.]*\.[A-Za-z])")
PAN=re.compile(B+r"[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]"+E,re.I)
IFSC=re.compile(B+r"[A-Z]{4}0[A-Z0-9]{6}"+E,re.I)
NUM=re.compile(r"(?<![\w@.,/])\+?\d(?:[ -]?\d){7,18}(?![\w@/]|[.,]\d)")
DATE=re.compile(rf"(?<!\w)(?:\d{{1,2}}[/.-]\d{{1,2}}[/.-](?:19|20)?\d\d|\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH},?\s+(?:19|20)\d\d)(?!\w)",re.I)
SPOKEN=re.compile(rf"\b(?:(?:{NUMW})\b[ ,-]*){{8,}}",re.I)

def classify_number(text,m):
    """Decide what a long run of digits is. Returns a label or None."""
    raw=m.group(); d=re.sub(r"\D","",raw); n=len(d)
    before=text[max(0,m.start()-40):m.start()]; around=before+" "+text[m.end():m.end()+25]
    if TOLL.match(d): return None
    if n in(13,14,15,16,19) and d[0] in "3456" and luhn_ok(d) and not (n<16 and ACCOUNT_W.search(before)) and not REF_W.search(before): return "CARD"
    if REF_W.search(before): return None
    if n==12 and d[0] in "23456789":
        if d[:2]=="91" and d[2] in "6789" and raw.startswith("+"): return "PHONE"
        if verhoeff_ok(d) or AADHAAR_W.search(around): return "AADHAAR"
    if (n==10 and d[0] in "6789") or (n==11 and d[0]=="0" and d[1] in "6789") or (n==12 and d[:2]=="91" and d[2] in "6789"):
        return "ACCOUNT" if ACCOUNT_W.search(before[-15:]) else "PHONE"
    if 9<=n<=18 and ACCOUNT_W.search(around): return "ACCOUNT"
    return None

def find(text):
    out=[]
    for rx,l in((EMAIL,"EMAIL"),(UPI,"UPI"),(PAN,"PAN"),(IFSC,"IFSC")):
        out+=[(m.start(),m.end(),l) for m in rx.finditer(text)]
    for m in NUM.finditer(text):
        l=classify_number(text,m)
        if l: out.append((m.start(),m.end(),l))
    for m in DATE.finditer(text):
        y=re.search(r"(?:19|20)\d\d$",m.group())   # an old date is probably a birth date
        if DOB_W.search(text[max(0,m.start()-30):m.end()+20]) or (y and int(y[0])<=2010): out.append((m.start(),m.end(),"DOB"))
    for m in SPOKEN.finditer(text): out.append((m.start(),m.start()+len(m.group().rstrip(" ,-")),"PHONE"))
    return out
