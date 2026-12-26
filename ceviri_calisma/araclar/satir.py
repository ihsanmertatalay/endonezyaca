"""Kurulmuş sayfaları gerçek Türkçe sayfalarla satır satır (paragraf) karşılaştırır:
satır sayısı, baş ayraç/tırnak, son noktalama. satir.py [--goster]"""
from ortak import *
import sys
from birlestir import yukle,kitap_kur
from uydur import kitap_uydur
from multiprocessing import Pool
SON=re.compile(r'([.!?:…;,])?[\s"”»\')\]}*]*$')
def son(s):
    s=s.rstrip()
    if re.search(r'\]$|[%s]$'%ARC,s): return 'A'
    m=re.search(r'([.!?:…;,]+)["”»\')\]}*\-—\s]*$',s); return m.group(1)[-1] if m else 'x'
def bas(s):
    m=re.match(r'[\s*]*([({"“\[]?)',s); return {'“':'"'}.get(m.group(1),m.group(1))
T=M=S=None
def kitap(b):
    R=[]
    if 1:
        pg,ek=kitap_kur(b,T,M); pg=kitap_uydur(b,S[b],pg,ek)
        P=S[b]
        for pi,p in enumerate(P):
            ns=next((q['sayfa'] for q in P[pi+1:] if q['metin'].strip()),None); nf=re.sub(r'^\W+','',pg.get(ns,'') if ns else '')[:1]
            x=[l.strip() for l in p['metin'].split('\n') if l.strip()]; y=[l.strip() for l in pg.get(p['sayfa'],'').split('\n') if l.strip()]
            if len(x)!=len(y): R.append(('SATIR',b,p['sayfa'],'%d/%d'%(len(x),len(y)),'','')); continue
            for i,(a,c) in enumerate(zip(x,y)):
                sa,sc=son(a),son(c); sonsatir=i==len(x)-1
                if sonsatir and (nf.islower() or not re.match(r'\W*[A-ZÇĞİÖŞÜ]',nf) ): sa='A'
                if re.search(r'\((R\.|A\.|K\.|ra|ks)[^()]{0,12}\)\W*$',a): sa='A'
                if sa in '.!?:…' and sc in 'x,;': R.append(('SON',b,p['sayfa'],sa+sc,a[-90:],c[-90:]))
                elif sa=='x' and sc in '.' and not sonsatir and len(a)<70: R.append(('FAZLA',b,p['sayfa'],sa+sc,a[-90:],c[-90:]))
                if bas(a)!=bas(c) and (bas(a) in '({' and bas(a) or bas(c) in '({' and bas(c)): R.append(('BAŞ',b,p['sayfa'],bas(a)+'/'+bas(c),a[:80],c[:80]))
                for q in '()','{}':
                    if a.count(q[0])-a.count(q[1])!=c.count(q[0])-c.count(q[1]): R.append(('AYRAÇ'+q,b,p['sayfa'],'%d/%d'%(a.count(q[0])-a.count(q[1]),c.count(q[0])-c.count(q[1])),a[:50]+' … '+a[-40:],c[:50]+' … '+c[-40:]))
                if (a.count('"')%2)!=(c.count('"')%2): R.append(('TIRNAK',b,p['sayfa'],'%d/%d'%(a.count('"'),c.count('"')),a[:50]+' … '+a[-40:],c[:50]+' … '+c[-40:]))
    return R
def main():
    global T,M,S
    T,M=yukle(); S=sayfalar()
    with Pool(4) as p: R=[r for x in p.map(kitap,[k['kod'] for k in kitaplar()],1) for r in x]
    c=collections.Counter(r[0] for r in R); print(dict(c))
    for r in R:
        if '--goster' in sys.argv and (len(sys.argv)<3 or r[0] in sys.argv[2:]): print(*r,sep=' | ')
if __name__=='__main__': main()
