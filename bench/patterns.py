"""Builds thousands of different training sentences from small interchangeable parts."""
import random
ROLE="mere bhai,meri behen,meri wife,mere papa,meri mummy,mere pati,mera beta,meri beti,mere chacha,mere padosi,mera roommate,meri saas,agent,manager,branch manager,officer,executive,cashier,guarantor,nominee,account holder,customer,mr,mrs,ms,dr,shri,smt,sir,madam,mere uncle,my brother,my wife,my father,my colleague,my tenant,dukandar,delivery boy,ek aadmi,ek ladka".split(",")
HON=["ji","sir","madam","bhai","bhaiya","didi","uncle","aunty","sahab","mam","","","","",""]
POST=["ne","ka","ki","ke","ko","se","aur main","wala","bhi","hi","to","tak","ke paas","ke liye","ke saath","ke naam pe","ke naam se","ke account me"]
VERB="call kiya,bola tha,form bharwaya,paisa bheja,account khulwaya,refund maanga,galat jaankari di,document diye,loan liya,cheque diya,sign kiya,complaint ki,baat ki,kaam kar diya,mana kar diya,dhamki di,policy bechi,paise nikale,card use kiya,message kiya,bataya,milne bulaya,update karwaya".split(",")
STATE="account band ho gaya,loan reject ho gaya,card kho gaya,paisa nahi aaya,naam galat hai,phone nahi lag raha,salary atak gayi,KYC pending hai,form reject hua,EMI kat gayi,cheque bounce ho gaya,statement chahiye,refund kab aayega,number badal gaya,death ho gayi hai,signature match nahi hota,passbook nahi mili,limit kam hai,balance dikhao,password bhool gaya".split(",")
TIME="kal,aaj,parso,subah,do din pehle,last week,abhi,monday ko,shaam ko,pichle mahine,,,,,".split(",")
OPEN="hello,hi,namaste,sir,madam,bhai,dear team,respected sir,suniye,please,hey,good evening,,,,,,,".split(",")
END="please check,jaldi karo,help kijiye,kya karu,batao,urgent hai,thanks,dhanyawad,kab tak hoga,pls reply,koi jawab nahi,,,,,,,".split(",")
SELF=["mera naam {NAME} hai","main {NAME} bol raha hu","{NAME} bol rahi hoon","I am {NAME}","this is {NAME}","my name is {NAME}","{NAME} here","myself {NAME}","{NAME} this side","naam {NAME}","name: {NAME}","naam: {NAME}, mobile {PHONE}","{NAME}, {PHONE}","regards {NAME}","thanks and regards, {NAME}","yours faithfully {NAME}","- {NAME}","main {NAME} {ADDRESS} se","{NAME} from {ADDRESS}","customer name {NAME}"]
THIRD=["{NAME} kaun hai","{NAME} se baat karwao","{NAME} ko bulao","{NAME} ko jaante ho kya","kya {NAME} wahan hai","spoke to {NAME} yesterday","{NAME} told me it is done","please contact {NAME}","{NAME} is not picking up","I gave the form to {NAME}","your staff {NAME} was rude","joint holder {NAME} hai","naam {NAME} karna hai","naam {NAME} likha hai","{NAME} aur {NAME} partner hai","{NAME}, {NAME} aur {NAME} teeno","{NAME} nahi mila","{NAME} mera dost hai","{NAME} kab aayega","{NAME} chala gaya","{NAME} aaya tha","{NAME} aayi thi","{NAME} rehta hai yahan","assigned to {NAME}","{NAME} has left the company"]
LIVE=["mera pata {ADDRESS} hai","address: {ADDRESS}","address {ADDRESS}","main {ADDRESS} me rehta hu","hum {ADDRESS} me rehte hain","ghar {ADDRESS} me hai","I live at {ADDRESS}","I stay in {ADDRESS}","{ADDRESS} pe bhej do","{ADDRESS} par deliver karna","card {ADDRESS} bhejna hai","office {ADDRESS} me hai","purana address {ADDRESS} hata do","shifted to {ADDRESS}","{ADDRESS} se bol raha hu","dukan {ADDRESS} par hai","location {ADDRESS}","{ADDRESS} me ghar liya hai","send it to {ADDRESS}","permanent address {ADDRESS} hai","{ADDRESS} aa jao","mera ghar {ADDRESS}","pickup from {ADDRESS}","jo {ADDRESS} me hai wahan"]
IDS=["mera number {PHONE} hai","call {PHONE}","aadhaar {AADHAAR} hai","pan {PAN}","account {ACCOUNT} ifsc {IFSC}","upi {UPI}","email {EMAIL}","card {CARD}","dob {DOB}","{PHONE} pe call karo"]
# Ordinary messages, including words that are also names or places.
SUBJ="paisa,refund,loan,card,app,OTP,statement,cheque book,balance,net banking,ATM,branch,customer care,EMI,interest,cashback,insurance,locker,FD,limit,portal,website,recharge,ticket,receipt,passbook,aapka staff,mera kaam,bank wale,mera beta,meri wife,mere papa,manager,agent,koi officer,delivery boy".split(",")
PRED="nahi aaya,atak gaya,band hai,kaam nahi karta,kab milega,kharab hai,mil gaya,reject ho gaya,nahi khul raha,slow hai,badhao,cancel karo,chahiye,kat gaya,wapas karo,update nahi hua,jawab nahi deta,busy hai,ka charge kitna hai,ka status batao,ke liye kya karna hoga,ke baare me batao,ki jaankari do,phone nahi uthata,ne kuch nahi kiya,ne galat bola,ko bol do,se baat karo,se pareshan hu,me problem hai,theek karo".split(",")
AMB=["asha hai ki {S} {P}","koi asha nahi bachi","pooja ke time {S} {P}","ghar me pooja thi","suraj nikal gaya par {S} {P}","suraj ki tarah","jyoti jala di","deepak jala do","kiran nazar nahi aati","jeevan me pehli baar","mamta ki baat hai","vijay hui hamari","vinay se bola tha","mere jeevan ki kamai","sheetal hawa","komal haath","bharti nikli hai kya bank me","bharti ka form","santosh nahi hua service se","mujhe santosh hai","sapna tha ghar ka","pyar se bola","khushboo achhi hai","ganga nahaya","sangeet class ki fees","kavita likhi hai","chand dikh gaya","chandni raat","uday hua","vikalp do mujhe","vishwas nahi raha","vishwas uth gaya {S} se","aarti ka time tha","neeti galat hai","shakti nahi hai ladne ki","dharam sankat hai","sagar jitna karz","badal gaya {S}","barkha ho rahi thi","tara jaisa","sandhya ka samay","subah se shaam ho gayi"]
ORG="HDFC,ICICI,SBI,Axis Bank,Kotak,Tata Motors,Bajaj Finserv,Paytm,PhonePe,Amazon,Flipkart,Swiggy,LIC,Mahindra,Airtel,Muthoot,Maruti,Birla,Godrej,Ola,Uber,Myntra,IRCTC,Yes Bank,PNB,Google Pay".split(",")
ORGT=["{O} ka {S} {P}","{O} se {S} {P}","{O} wale call karte hai","{O} me {S} {P}","{O} ne {S} band kar diya","kya {O} se transfer hoga","{O} app {P}"]
EN="how do I close my account|please block my card|what are the charges for this service|I want to increase my limit|my application is still pending|why was I charged twice|when will the branch open|kindly send me the statement|the app keeps crashing|can I prepay my loan|I am not happy with the service|need help with login|is there any offer on personal loan|your staff was very rude|I have been waiting for an hour|please call me back|do you provide education loan|nobody is responding to my mail|my request was rejected without reason|tell me the interest rate".split("|")
NUMT=["{AMT} rupaye kat gaye","{AMT} ka {S} {P}","transaction id {TXN} fail","utr {TXN}","order id {TXN}","ref no {TXN} check karo","OTP {OTP} galat hai","{DATE} ko payment kiya","{DATE} tak {S} chahiye","amount {AMT} pending"]
def j(*p): return " ".join(x for x in p if x)
def private(r):
    C=r.choice; k=r.random()
    if k<.18: c=C(SELF)
    elif k<.36: c=C(THIRD)
    elif k<.62: c=j(C(TIME),C(ROLE) if r.random()<.4 else "","{NAME}",C(HON),C(POST),C([C(VERB),C(STATE)]))
    elif k<.68: c=j(C(ROLE),"ka naam","{NAME}","hai")
    elif k<.92: c=C(LIVE)
    else: c=C(IDS)
    if r.random()<.25: c+=C([", "," , "," aur ",". "])+C(IDS+SELF+THIRD+LIVE)
    return c
def ordinary(r):
    C=r.choice; k=r.random()
    if k<.4: c=j(C(TIME),C(SUBJ),C(PRED))
    elif k<.6: c=C(AMB)
    elif k<.75: c=C(ORGT).replace("{O}",C(ORG))
    elif k<.87: c=C(EN)
    else: c=C(NUMT)
    return c.replace("{S}",C(SUBJ)).replace("{P}",C(PRED))
def sentence(r):
    C=r.choice; x=r.random()
    c=ordinary(r) if x<.35 else private(r)
    if x>.35 and r.random()<.35: c=C([c+C([", "," ",". "])+ordinary(r),ordinary(r)+C([", "," ",". "])+c])
    s=j(C(OPEN)+C([""," ",","]) if r.random()<.5 else "",c,C(END) if r.random()<.5 else "").strip(" ,")
    y=r.random()
    if y<.3 and s[0]!="{": s=s[0].upper()+s[1:]
    return s+C(["","","",".","!","?"])
