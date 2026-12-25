import sys
from birlestir import *
from birim import fold
T,M=yukle(True); S=sayfalar(); n=0;bad=[]
for b in sys.argv[1:]:
    pg,ek=kitap_kur(b,T,M,'Meali')
    for p in S[b]:
        f=lambda s: fold([w for w in norm2(re.sub(r'\b(A\.?S?\.?M\.?)\b','',re.sub('[%s]'%ARC,'',s))).split() if w not in('asm','am')])
        a=f(p['metin']); c=f(pg.get(p['sayfa'],'')); n+=1
        if a!=c and abs(len(a)-len(c))+sum(1 for i,j in zip(a,c) if i!=j)>0: 
            i=next((i for i in range(min(len(a),len(c))) if a[i]!=c[i]),min(len(a),len(c))); bad.append((b,p['sayfa'],a[max(0,i-20):i+30],c[max(0,i-20):i+30]))
print(n,'sayfa, fark',len(bad)); [print(x) for x in bad[:6]]
