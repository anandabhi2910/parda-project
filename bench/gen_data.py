"""Synthetic Hinglish support messages. Names, places and sentence templates used for
train and test do not overlap, so the test measures generalisation, not memory."""
import json, random, re
from parda.rules import verhoeff_digit, luhn_digit

FIRST = {
"train": """Ramesh Suresh Mahesh Rajesh Mukesh Dinesh Naresh Amit Sumit Rohit Mohit Ankit Nikhil Akhil Rahul Sachin Vivek Abhishek Manish Ashish Satish Girish Harish Rakesh Lokesh Yogesh Sanjay Ajay Vijay Vinay Sunil Anil Kapil Nitin Jatin Sanjeev Rajeev Arun Varun Tarun Karan Arjun Pawan Naveen Praveen Santosh Ashok Alok Vinod Pramod Manoj Pankaj Neeraj Dheeraj Gaurav Saurabh Priya Neha Sneha Rekha Seema Reema Geeta Seeta Anita Kavita Lalita Mamta Shweta Pallavi Swati Aarti Bharti Shruti Preeti Sheetal Komal Payal Kajal Rani Madhuri Kiran Asha Pooja Suraj Jyoti Deepak Imran Salman Irfan Rizwan Faizan Arif Asif Javed Naseem Shabana Farhana Rukhsana Ayesha Zoya Fatima Ali Harpreet Manpreet Jaspreet Simran Balwinder Kuldeep Lakshmi Saraswati Padma Radhika Karthik Ganesh Murugan Senthil Arvind Srinivas Ravi Prakash John Thomas Joseph Mary Biju Shaji Subrata Debashish Sourav Partha Moumita Sharmila Hemant Jignesh Hardik Bhavesh Nilesh Chetan Kalpana Vandana Archana Rinku Pinky Guddu Bablu""",
"test": """Omkar Tushar Kunal Vishal Siddharth Aditya Harshit Lakshay Devendra Jitendra Upendra Gajanan Balram Shyam Gopal Kishore Umesh Kamlesh Akanksha Divya Nisha Ritu Megha Sonali Vaishali Rashmi Smita Usha Shanti Roshni Prem Anand Khushi Kamran Zubair Shahid Tabassum Nargis Sadia Amandeep Gurmeet Paramjit Revathi Selvam Balaji Ananthan Joby Annamma Tapas Mrinal Ankush Prajakta Ketan Parul Rupali Sangeeta Tsering Bhaskar Nagesh"""}
LAST = {
"train": """Kumar Sharma Verma Gupta Singh Yadav Mishra Tiwari Pandey Dubey Joshi Agarwal Jain Mehta Shah Patel Desai Kulkarni Patil Jadhav Pawar More Shinde Reddy Rao Naidu Iyer Nair Menon Pillai Khan Ansari Shaikh Siddiqui Qureshi Gill Sandhu Dhillon Das Ghosh Bose Dutta Roy Sen Mukherjee Thakur Chauhan Rathore Saxena Srivastava Bajaj Kaur Devi Begum""",
"test": """Bhardwaj Tripathi Awasthi Solanki Parmar Trivedi Deshmukh Gaikwad Bhosale Gowda Hegde Shetty Kurian Varghese Farooqui Hashmi Mirza Grewal Sidhu Chatterjee Banerjee Biswas Baruah Saikia Meena Gurjar Prajapati Maurya Kushwaha Bisht Rawat Negi Tata"""}
CITY = {"train":"Delhi Mumbai Kolkata Chennai Jaipur Kanpur Patna Bhopal Indore Nagpur Surat Ludhiana Agra Varanasi Ranchi Raipur Gwalior Meerut Gorakhpur Noida".split(),
"test":"Lucknow Pune Hyderabad Guwahati Kochi Mysuru Jodhpur Bareilly Dehradun Siliguri Nashik Rajkot Madurai Cuttack Aligarh".split()}
AREA = {"train":"Shastri Nagar,Gandhi Nagar,Civil Lines,Model Town,Rajendra Nagar,Laxmi Nagar,Andheri East,Salt Lake,Karol Bagh,Ashok Vihar,Sector 12,Vikas Puri,Kidwai Nagar,Boring Road".split(","),
"test":"Indira Colony,Kothrud,Gachibowli,Hazratganj,Beltola,Vaishali Enclave,Edappally,Adarsh Puram,Mansarovar,Sector 62,Zoo Road,Banjara Hills".split(",")}
MARK = {"train":"shiv mandir,sbi bank,bada masjid,railway station,sarkari school,petrol pump,bus stand,ration dukaan".split(","),
"test":"durga mandir,gurudwara,post office,sabzi mandi,civil hospital,water tank,reliance fresh,purana pul".split(",")}
ADDR = {"train":["{n}, {area}, {city}","house no {n}, {area}, {city} {pin}","{mark} ke peeche, {area}, {city}","{mark} ke paas, gali no {s}, {city}","flat {n}, {area}, {city} - {pin}","H.No. {n}, Street {s}, {area}, {city}","village {area}, dist {city}","{area}, {city}","{city}","{area}","near {mark}, {area}, {city}","makaan no {n}, {mark} ke saamne, {city}"],
"test":["{mark} ke bagal me, {area}, {city}","plot {n}, {area}, near {mark}, {city} {pin}","{s} no gali, {mark} ke saamne, {area}, {city}","{n}/{s} {area} {city}","C-{n}, 2nd floor, {area}, {city}-{pin}","{area} me {mark} ke paas, {city}"]}
T = {"train":"""mera naam {NAME} hai aur mera number {PHONE} hai
Hello, I am {NAME}. My registered mobile is {PHONE}
main {NAME} bol raha hoon {ADDRESS} se
{NAME} ne kal call kiya tha branch se
{NAME} ka loan reject ho gaya, reason batao
mere bhai {NAME} ka account band ho gaya hai
{NAME} ji se baat karni hai loan ke liye
sir {NAME} here, statement bhejo {EMAIL} pe
mera address hai {ADDRESS}
naya pata {ADDRESS} update kar do
please deliver card to {ADDRESS}
ghar shift ho gaya hai, ab {ADDRESS} me rehta hu
mera aadhaar {AADHAAR} update nahi ho raha
aadhaar number {AADHAAR} aur pan {PAN} link karna hai
PAN card number {PAN} hai mera
account {ACCOUNT} me paisa nahi aaya
a/c no {ACCOUNT} ifsc {IFSC} pe neft kiya tha
upi {UPI} se payment fail ho gaya
{UPI} pe refund bhej do
credit card {CARD} kho gaya hai
card number {CARD} pe galat charge laga hai
call me on {PHONE} after 5 pm
mera {PHONE} number band hai, naya {PHONE} hai
date of birth {DOB} hai
DOB: {DOB}, naam: {NAME}
{NAME} aur {NAME} ka joint account hai
nominee ka naam {NAME} hai
agent {NAME} ne galat jaankari di
{NAME} madam ne bola tha 2 din me ho jayega
Dear team, this is {NAME} from {ADDRESS}
{NAME} se poocho usko pata hai
guarantor {NAME}, phone {PHONE}
mujhe asha hai ki paisa wapas milega
pooja ke liye loan chahiye tha
aaj suraj bahut tez hai, branch kab khulegi
jyoti jal rahi thi tab light gayi
EMI {AMT} rupaye do baar kat gaya
transaction id {TXN} fail dikha raha hai
order number {TXN} ka refund kab aayega
HDFC Bank ka app nahi chal raha
Bajaj Finance se call aa raha hai baar baar
mera loan {AMT} ka approve hua par paisa nahi aaya
interest rate kitna hai personal loan ka
OTP {OTP} aa raha hai par login nahi ho raha
branch ka time kya hai saturday ko
payment {DATE} ko kiya tha abhi tak update nahi hua
Tata Motors ki gaadi ke liye loan milega kya
paisa kat gaya lekin recharge nahi hua
Please close my loan account and send NOC
Amazon pe order kiya tha, cashback nahi mila
kiran dikhi thi umeed ki, par loan reject ho gaya
customer care koi phone nahi uthata
State Bank ka ATM kharab hai
ye charge {AMT} kis baat ka hai
Kya Priority account me minimum balance chahiye
Jaldi solve karo warna complaint karunga
Sir mera net banking lock ho gaya""",
"test":"""namaste, {NAME} bol rahi hu, mobile {PHONE}
hi {NAME} this side, contact no. {PHONE}
humare ghar aao na {ADDRESS}, sab documents ready hai
{NAME} bhaiya ne mera form jama kiya tha
cheque {NAME} ke naam se banana hai
passbook me naam {NAME} chahiye, galat chhapa hai
kal {NAME} aayi thi verification ke liye
courier yahan bhejna: {ADDRESS}
hum log {ADDRESS} me rehte hai, koi agent bhejo
{ADDRESS} wale address pe card nahi pahucha
kyc ke liye {AADHAAR} diya tha
ye raha aadhar: {AADHAAR}, pan: {PAN}
{PAN} invalid bata raha hai website
salary {ACCOUNT} khate me aati hai, ifsc code {IFSC}
gpay se {UPI} ko bheja tha, atka hua hai
mera debit card {CARD} machine me phas gaya
statement {EMAIL} par chahiye
whatsapp kar dijiye {PHONE} par
janm din {DOB} hai, galat chhap gaya
{NAME}, {DOB}, {PHONE}, please verify
co-applicant {NAME} hai, unka pan {PAN}
usne {NAME} ko paise bhej diye galti se
relationship manager {NAME} phone nahi uthate
humein shanti chahiye, itne call mat karo
prem se bolo to kaam ho jata hai
bahut anand aaya service se
khushi hui ki refund mil gaya
roshni kam thi isliye photo saaf nahi aayi
reference no {TXN} se check karo
{AMT} ka bill do baar bhar diya
pin code change karne ka option kahan hai, code {OTP}
{DATE} tak ka statement chahiye
ICICI Lombard ka policy renew nahi ho raha
Swiggy pe card decline ho gaya
gold loan ka byaj kitna lagega
Mera cibil score kaise badhega
Kotak ki app me biometric kaam nahi karta
Do I need a guarantor for education loan
fastag recharge ho gaya par balance zero hai
Agar aaj tak nahi hua to account band kar dunga"""}

def digits(r,n): return "".join(r.choice("0123456789") for _ in range(n))
def group(s,k,sep): return sep.join(s[i:i+k] for i in range(0,len(s),k))
def name(r,sp):
    f=r.choice(FIRST[sp].split()); 
    if r.random()<.55: f+=" "+r.choice(LAST[sp].split())
    x=r.random()
    return f.lower() if x<.45 else f.upper() if x<.5 else f
def rich_name(r):
    """Training only: titles, initials, three-part and apostrophe names."""
    n=name(r,"train"); x=r.random(); one=r.choice(FIRST["train"].split())
    if x<.05: n=r.choice(["Late ","Shri ","Smt ","Md ","Md. ","Mohd ","Dr. ","Mr. ","Sri "])+n
    elif x<.09: n=r.choice("ABCDGHKLMNPRSTV")+r.choice([". "," "])+n
    elif x<.12: n=n+" "+r.choice("ABCDGHKLMNPRSTV")
    elif x<.18: n=one+" "+name(r,"train").title()
    elif x<.20: n=one+" "+r.choice(["D'Costa","D'Mello","O'Brien","De Sa"])
    elif x<.26: n=r.choice("chotu golu sonu monu bittu munna babli dimpy lucky tinku pappu gudiya chhotu raja bunty".split())
    return n
def rich_address(r):
    """Training only: addresses assembled from parts in varied orders."""
    C=r.choice; w=C(FIRST["train"].split()+LAST["train"].split()); n=r.randint(1,999); s=r.randint(1,30)
    unit=C([f"flat {n}",f"h no {n}",f"house number {n}",f"{n}",f"door no {n}-{s}",f"{n}/{s}",f"plot no {n}",f"shop no {s}",f"room {s}",f"{C('ABCDEFGH')}-{n}",f"makaan {n}",f"quarter {n}",f"{s}th floor",f"{n} {w} road"])
    bld=C([f"{w} apartment",f"{w} residency",f"{w} tower",f"{w} bhawan",f"{w} heights",f"{w} niwas",f"{w} complex",f"{w} society"])
    spot=C(MARK["train"]+[f"{w} general store",f"{w} medical",f"{w} hospital",f"{w} school","shiv mandir","kali mandir","masjid","church","talab","metro station","police chowki","chowk","dairy","park","school","bank","hotel","cinema"])
    lm=C(["near {x}","opp {x}","opposite {x}","behind {x}","{x} ke paas","{x} ke peeche","{x} ke saamne","{x} ke bagal me","{x} ke upar","{x} ke niche","{x} wali gali","{x} se aage"]).replace("{x}",spot)
    lane=C([f"gali no {s}",f"gali number {s}",f"{s}th cross",f"lane {s}",f"ward no {s}",f"sector {s}",f"block {C('ABCDEFGH')}",f"phase {C('123')}",f"{w} marg",f"{w} road",f"mg road"])
    loc=C(AREA["train"]+[w+C([" nagar","pur"," colony"," vihar"," ganj"," puram"," enclave"," layout","wadi","guda"])])
    rural=C([f"village {w}pur",f"gram {w}pur",f"post {w}ganj",f"tehsil {w}pur",f"thana {w}ganj",f"gaon {w}pur"])
    city=C(CITY["train"]); city=C([city,city,"dist "+city,"zila "+city,city+" "+str(r.randint(110001,799999)),city+"-"+str(r.randint(110001,799999))])
    k=r.random()
    if k<.2: parts=[C([city,loc,loc+", "+city])]
    elif k<.35: parts=[rural]+([rural.split()[0]+" "+w.lower()+"pur"] if r.random()<.3 else [])+[city]
    else: parts=[p for p,q in((unit,.6),(bld,.35),(lm,.45),(lane,.45),(loc,.6),(city,.75)) if r.random()<q] or [loc,city]
    if r.random()<.15 and len(parts)>2: r.shuffle(parts)
    a=C([", ",", ",", "," ",","]).join(parts); return a.lower() if r.random()<.5 else a.title() if r.random()<.3 else a
def value(t,r,sp):
    if sp=="rich":
        if t=="NAME": return rich_name(r)
        if t=="ADDRESS" and r.random()<.85: return rich_address(r)
        sp="train"
    if t=="NAME": return name(r,sp)
    if t=="ADDRESS":
        a=r.choice(ADDR[sp]).format(n=r.randint(1,999),s=r.randint(1,20),area=r.choice(AREA[sp]),city=r.choice(CITY[sp]),mark=r.choice(MARK[sp]),pin=r.randint(110001,799999))
        return a.lower() if r.random()<.5 else a
    if t=="PHONE":
        p=r.choice("6789")+digits(r,9); return r.choice([p,p,p,p[:5]+" "+p[5:],"+91 "+p,"+91-"+p,"0"+p,group(p[:6],3,"-")+"-"+p[6:]])
    if t=="AADHAAR":
        a=r.choice("23456789")+digits(r,10); a+=verhoeff_digit(a); return r.choice([a,group(a,4," "),group(a,4,"-")])
    if t=="PAN":
        p="".join(r.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(3))+"P"+r.choice("ABDGKMRSVY")+digits(r,4)+r.choice("ABCDEFGHJK"); return p.lower() if r.random()<.25 else p
    if t=="ACCOUNT": return r.choice("123456789")+digits(r,r.choice([10,11,13,14]))
    if t=="IFSC": return r.choice(["SBIN","HDFC","ICIC","PUNB","UTIB","KKBK"])+"0"+digits(r,6)
    if t=="CARD":
        c=r.choice(["4","51","60"]); c+=digits(r,15-len(c)); c+=luhn_digit(c); return r.choice([c,group(c,4," "),group(c,4,"-")])
    h=re.sub(r"\W+",r.choice([".","_",""]),name(r,sp).lower())+r.choice(["",digits(r,2)])
    if t=="UPI": return h+"@"+r.choice(["okaxis","oksbi","ybl","paytm","okhdfcbank","upi"])
    if t=="EMAIL": return h+"@"+r.choice(["gmail.com","yahoo.co.in","outlook.com","rediffmail.com"])
    if t=="DOB": return r.choice([f"{r.randint(1,28):02}/{r.randint(1,12):02}/{r.randint(1955,2005)}",f"{r.randint(1,28)}-{r.randint(1,12)}-{r.randint(1955,2005)}",f"{r.randint(1,28)} {r.choice('jan feb march april may june july aug sept oct nov dec'.split())} {r.randint(1955,2005)}"])
    if t=="AMT": return str(r.randint(100,99999))
    if t=="TXN": return digits(r,r.choice([9,12,12,15]))
    if t=="OTP": return digits(r,6)
    if t=="DATE": return f"{r.randint(1,28):02}/{r.randint(1,12):02}/2026"
NEG={"AMT","TXN","OTP","DATE"}
def fill(tpl,r,sp):
    out="";sp_=[];pos=0
    for m in re.finditer(r"\{(\w+)\}",tpl):
        out+=tpl[pos:m.start()]; v=value(m[1],r,sp); s=len(out); out+=v; pos=m.end()
        if m[1] not in NEG: sp_.append([s,len(out),m[1]])
    out+=tpl[pos:]
    return {"text":out,"spans":sp_}
def parse_hard(path):
    res=[]
    for l in open(path,encoding="utf8"):
        l=l.strip()
        if not l or l[0]=="#": continue
        out="";sp=[];pos=0
        for m in re.finditer(r"<(\w+)>(.*?)</\1>",l):
            out+=l[pos:m.start()]; s=len(out); out+=m[2]; sp.append([s,len(out),m[1]]); pos=m.end()
        res.append({"text":out+l[pos:],"spans":sp})
    return res
def add_public_names():
    """Widen training names with Faker's public Indian lists, minus every held-out test name."""
    from faker.providers.person.en_IN import Provider as P
    ban={w.lower() for w in (FIRST["test"]+" "+LAST["test"]).split()}
    for k,src in(("F",P.first_names),("L",P.last_names)):
        d=FIRST if k=="F" else LAST
        d["train"]=" ".join(sorted({w for w in d["train"].split()+list(src) if " " not in w and w.lower() not in ban}))
def make_varied(n,seed):
    from bench import patterns
    r=random.Random(seed); return [fill(patterns.sentence(r),r,"rich") for _ in range(n)]
def make(sp,n,seed):
    r=random.Random(seed); ts=T[sp].split("\n"); rows=[];seen=set()
    while len(rows)<n:
        x=fill(ts[len(rows)%len(ts)] if len(rows)<2*len(ts) else r.choice([t for t in ts if "{" in t]),r,sp)
        if x["text"] in seen and "{" in x["text"]: continue
        rows.append(x)
    return rows
if __name__=="__main__":
    test=make("test",1000,3); dev=make("train",500,2)      # dev: old-style sentences, never trained on
    add_public_names()
    for f,d in {"train":make_varied(40000,1),"dev":dev,"test":test,"hard":parse_hard("bench/hard_set.txt"),"final":parse_hard("bench/final_set.txt")}.items():
        with open(f"data/{f}.jsonl","w",encoding="utf8") as o:
            for x in d: o.write(json.dumps(x,ensure_ascii=False)+"\n")
        print(f,len(d),"messages",sum(len(x["spans"]) for x in d),"entities")
