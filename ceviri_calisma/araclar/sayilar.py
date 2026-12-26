"""Yazıyla ve rakamla yazılmış sayıları iki dilde çözüp birim birim karşılaştırır. sayilar.py [--goster]"""
import re,sys,collections
from birlestir import U,yukle
TR={'bir':1,'iki':2,'üç':3,'dört':4,'beş':5,'altı':6,'yedi':7,'sekiz':8,'dokuz':9,'on':10,'yirmi':20,'otuz':30,'kırk':40,'elli':50,'altmış':60,'yetmiş':70,'seksen':80,'doksan':90}
ORT={'birinci':1,'ikinci':2,'üçüncü':3,'dördüncü':4,'beşinci':5,'altıncı':6,'yedinci':7,'sekizinci':8,'dokuzuncu':9,'onuncu':10,'yirminci':20,'otuzuncu':30,'kırkıncı':40,'ellinci':50,'altmışıncı':60,'yetmişinci':70,'sekseninci':80,'doksanıncı':90}
C={'yüz':100,'bin':1000,'milyon':10**6,'milyar':10**9}; CO={'yüzüncü':100,'bininci':1000}
PAR=sorted(list(TR)+list(ORT)+list(C)+list(CO),key=len,reverse=True)
def bol(w):
    """bitişik yazılmış sayı sözcüğünü parçala; ek kalırsa (üçü, beşer, yüzer) None/ek"""
    o=[]; s=w
    while s:
        p=next((x for x in PAR if s.startswith(x)),None)
        if not p: break
        o.append(p); s=s[len(p):]
    return o,s
EK=re.compile(r"^(?:$|'.*|(?:s|ş)?[ıiuü](?:n|nı|ni|nu|nü|nda|nde|ndan|nden|nın|nin|nun|nün|na|ne|yla|yle|dır|dir|dur|dür)?$|(?:t|d)[ae]n?$|[ae]$|(?:n?[ıiuü]n)$|l[ae]r.*$|l[ıiuü].*$|y[ae]$|yi$|yı$|m[ıi]z$)")
def trsay(m):
    m=re.sub(r'\[Meali:.*?\]⟧','⟧',m,flags=re.S); m=m.replace('I','ı').replace('İ','i').lower()
    R=[]; cur=[]; 
    def bit():
        nonlocal cur
        if cur:
            t=0;g=0
            for p in cur:
                if p in TR: g+=TR[p]
                elif p in ORT: g+=ORT[p]
                elif p in ('yüz','yüzüncü'): g=(g or 1)*100 if g<10 else g+100
                else: k=C.get(p) or CO[p]; t+=(g or 1)*k; g=0
            R.append(t+g); cur=[]
    for w in re.findall(r"[a-zçğıöşüâîû]+(?:'[a-zçğıöşü]+)?|\d+|[^\w\s]|\s*\n",m):
        if re.match(r'\d',w): bit(); R.append(int(w)); continue
        b,s=bol(w.split("'")[0]) if w[0].isalpha() else ([],w)
        if b and (EK.match(s) if s else True) and not (s and len(b)==1 and b[0] in('on','bir','altı','bin','yüz','iki')and s in('a','u','i','ı','e','un','ın','in','dan','da','de','den','lar','ların','ların')and b[0]in('on','altı','bin','yüz')):
            cur+=b
            if s or "'" in w or b[-1] in ORT or b[-1] in CO: bit()
        else: bit()
    bit(); return R
ID={'satu':1,'dua':2,'tiga':3,'empat':4,'lima':5,'enam':6,'tujuh':7,'delapan':8,'sembilan':9,'nol':0}
def idsay(t):
    t=t.lower(); R=[];tot=0;g=0;son=None;var=False
    def bit():
        nonlocal tot,g,son,var
        if var: R.append(tot+g+(son or 0))
        tot=0;g=0;son=None;var=False
    for w in re.findall(r"[a-zâ'’\-]+|\d+|[^\w\s]|\n",t):
        w0=re.sub(r'^ke-?(?=satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|se)','',w); w0=re.sub(r'(?:nya|lah|pun)$','',w0) if w0 not in ID else w0
        if re.match(r'\d',w): bit(); R.append(int(w)); continue
        if w0=='pertama': bit(); R.append(1); continue
        if w0 in ID:
            if son is not None: bit()
            son=ID[w0]; var=True; continue
        if w0 in('sepuluh',): g+=10; son=None; var=True; continue
        if w0=='sebelas': g+=11; var=True; continue
        if w0=='seratus': g+=100; var=True; continue
        if w0=='seribu': tot+=1000; var=True; continue
        if w0 in('sejuta',): tot+=10**6; var=True; continue
        if var and w0=='belas': g+=10+(son or 0); son=None; continue
        if var and w0=='puluh': g+=10*(son or 1); son=None; continue
        if var and w0=='ratus': g+=100*(son or 1); son=None; continue
        if var and w0 in('ribu','juta','miliar'): tot+=(g+(son or 0) or 1)*{'ribu':1000,'juta':10**6,'miliar':10**9}[w0]; g=0; son=None; continue
        bit()
    bit(); return R
if __name__=='__main__':
    T,M=yukle(); n=0
    for u in U:
        a=collections.Counter(x for x in trsay(u['metin']) if x>10); b=collections.Counter(x for x in idsay(T[u['id']]) if x>10)
        e=a-b; f=b-a
        if e or f:
            n+=1
            if '--goster' in sys.argv: print(u['id'],'TR fazla',dict(e),'| ID fazla',dict(f))
    print('fark',n)
