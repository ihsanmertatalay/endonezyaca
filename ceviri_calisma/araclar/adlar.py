"""Risale adları (sıra sayısı + Söz/Mektub/Lem'a/Şua …) çeviride beklenen adla geçiyor mu; saya/-ku karışımı."""
from say import TT,ix
import re,json
from collections import Counter
bir=['','birinci','ikinci','üçüncü','dördüncü','beşinci','altıncı','yedinci','sekizinci','dokuzuncu']
on={'on':10,'yirmi':20,'otuz':30}
ib=['','Satu','Dua','Tiga','Empat','Lima','Enam','Tujuh','Delapan','Sembilan']
def ad(n):
    if n==1: return 'Pertama'
    if n<10: return 'Ke'+ib[n].lower()
    if n==10: return 'Kesepuluh'
    if n==11: return 'Kesebelas'
    if n<20: return 'Ke'+ib[n-10].lower()+' Belas'
    s='Ke'+ib[n//10].lower()+' Puluh'; return s+(' '+ib[n%10] if n%10 else '')
SAY={}
for t,v in on.items():
    SAY[{'on':'onuncu','yirmi':'yirminci','otuz':'otuzuncu'}[t]]=v
    for i in range(1,10): SAY[t+bir[i]]=v+i
for i in range(1,10): SAY[bir[i]]=i
TUR={"söz":'Kalimat',"mektub":'Surat',"lem'a":"Cahaya","şua":"Sinar","şuâ":"Sinar"}
low=lambda s:s.replace('İ','i').replace('I','ı').lower()
R=re.compile(r"\b(%s)[ \n]+(söz|mektub|lem'a|şu[aâ])(?![a-zçğıöşü]*(?:ât|at)\b)"%'|'.join(sorted(SAY,key=len,reverse=True)))
if __name__=='__main__':
    c=Counter(); e=[]
    for i,t in TT.items():
        if not isinstance(i,int): continue
        s=ix[i]['metin']
        for m in R.finditer(low(s)):
            if not s[m.start(2)].isupper(): continue
            n=SAY[m[1]]; b=TUR[m[2]]+' '+ad(n); c['toplam']+=1
            if b.lower() not in re.sub(r'\s+',' ',re.sub('⟦[^⟧]*⟧','',t)).lower().replace("’","'"): e.append((i,s[m.start():m.end()].replace('\n',' '),b))
    print(c,len(e)); json.dump(e,open('/tmp/claude-0/s/228844368510/scratchpad/adlar.json','w'),ensure_ascii=False)
    for i,a,b in e[:260]:
        t=re.sub(r'\s+',' ',TT[i]); k=b.split(' ',1)[1]; w=b.split()[0]
        m=re.search(re.escape(k),t,re.I); print(i,a,'→',b,'|',t[max(0,m.start()-30):m.end()+12] if m else [t[max(0,x.start()-10):x.end()+30] for x in re.finditer(w,t)][:3])
