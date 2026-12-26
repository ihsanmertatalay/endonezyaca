"""Kurulmuş sayfayı, o kitabın gerçek Türkçe sayfasının biçimine uydurur (metne söz eklemez/çıkarmaz):
 1) ortak birimden gelen satır bölünmesi aslında yoksa birleştirilir
 2) satırı bütünüyle saran ayraç ( ) [ ] { } aslındaki gibi yapılır
 3) aslında . ! ? ile biten paragraf noktasız kaldıysa nokta konur
 4) elle.json: tek tek belirlenmiş birleştirme düzeltmeleri [kod, sayfa, eski, yeni]"""
from ortak import *
AS=re.compile('^[%s]'%ARC); ES={'(':')','[':']','{':'}'}
def ar(l): return bool(AS.match(re.sub(r'^[\W_]+','',l) or l))
def hizala(x,y):
    """satır eşlemesi (i,j); Arapça satırlar çapa, uzunluk oranı maliyet"""
    n,m=len(x),len(y); INF=1e9; D=[[INF]*(m+1) for _ in range(n+1)]; Y={}; D[0][0]=0
    def c(a,b):
        if ar(a)!=ar(b): return 6
        if ar(a): return 0 if re.sub('[^%s]'%ARC,'',a[:40])==re.sub('[^%s]'%ARC,'',b[:40]) else 5
        import math; return 1.2*abs(math.log((len(b)+12)/(1.1*len(a)+12)))
    for i in range(n+1):
        for j in range(m+1):
            if i and j and D[i-1][j-1]+c(x[i-1],y[j-1])<D[i][j]: D[i][j]=D[i-1][j-1]+c(x[i-1],y[j-1]); Y[i,j]=(i-1,j-1)
            if i and D[i-1][j]+1.5<D[i][j]: D[i][j]=D[i-1][j]+1.5; Y[i,j]=(i-1,j)
            if j and D[i][j-1]+1.5<D[i][j]: D[i][j]=D[i][j-1]+1.5; Y[i,j]=(i,j-1)
    R=[]; i,j=n,m
    while i or j:
        a,b=Y[i,j]
        if a==i-1 and b==j-1: R.append((a,b))
        i,j=a,b
    return R[::-1]
def sarim(s):
    """satırı baştan sona saran ayraç türü"""
    if s[:1] not in ES: return ''
    o,k=s[0],ES[s[0]]; d=0; g=re.sub(r'[.!?…]+$','',s.rstrip())
    for i,h in enumerate(g):
        if h==o: d+=1
        elif h==k:
            d-=1
            if d==0: return o if i==len(g)-1 else ''
    return ''
NT=re.compile(r'[.!?](?:["”»)\]}]*)$')
def uydur(tr,idn,sonra_tr='',sonra_id=''):
    x=[l.strip() for l in tr.split('\n') if l.strip()]; y=[l.strip() for l in idn.split('\n') if l.strip()]
    if not x or not y: return idn,[]
    D=[]
    # 1) fazladan bölünme
    while len(y)>1:
        E=hizala(x,y); es={j:i for i,j in E}; hit=None
        for j in range(len(y)-1):
            a,b=y[j],y[j+1]
            if ar(a) or ar(b) or re.search(r'[.!?…:;\]}]["”)]*$|[%s]\W*$'%ARC,a) or not re.match(r'[a-z]',b): continue
            i=es.get(j,es.get(j+1))
            if i is None or (j in es and j+1 in es and es[j+1]!=es[j]): continue
            if len(a)<70 and len(x[i])>1.6*len(a)+20: hit=j; break
        if hit is None: break
        D.append(('BİRLEŞTİ',y[hit]+' ¶ '+y[hit+1][:60])); y[hit:hit+2]=[y[hit]+' '+y[hit+1]]
    E=hizala(x,y)
    for i,j in E:
        a,b=x[i],y[j]; 
        if ar(a) or ar(b): continue
        # 2) ayraç
        sa,sb=sarim(a),sarim(b); hs=re.match(r'\{\(?(?:Haşiye|\*)',a); 
        if not re.match(r'\{\(?(?:Catatan|\*)',b) and not hs:
            n=None
            if sa and sb and sa!=sb: n=sa+re.sub(r'%s([.!?…]*)$'%re.escape(ES[sb]),lambda m:ES[sa]+m.group(1),b[1:])
            elif sa and not sb:
                if b[:1] in ES: n=b+ES[b[0]] if b.count(b[0])>b.count(ES[b[0]]) else None
                elif b.count(ES[sa])>b.count(sa): n=sa+b
                else: n=sa+b+ES[sa]
            elif sb and not sa and a[:1] not in ES and not re.search(r'[)\]}]\W*$',a): n=re.sub(r'%s([.!?…]*)$'%re.escape(ES[sb]),lambda m:m.group(1),b[1:])
            if n and n!=b: D.append(('AYRAÇ',a[:40]+' | '+b[:50]+' … '+b[-25:]+' → '+n[:50]+' … '+n[-25:])); y[j]=b=n
        elif hs and sa and b[:1]!='{' and b.endswith('}') and b.count('}')>b.count('{'):
            n=('{*: ' if a.startswith('{*') else '{(Catatan): ')+b; D.append(('AYRAÇ',a[:40]+' | → '+n[:60])); y[j]=b=n
        elif hs and sa=='{' and b[:1]=='{' and b.count('{')>b.count('}'):
            n=b+'}'; D.append(('AYRAÇ',a[:40]+' | … → '+n[-60:])); y[j]=b=n
        elif not hs and re.match(r'\{\(?(?:Catatan|\*)',b):
            if re.match(r'Haşiye:$',a) and re.match(r'\{\(Catatan\):$',b): n='Catatan:'
            elif sb=='{' and a[:1]!='{': 
                n=re.sub(r'^\{\(?(?:Catatan|\*)\)?:? ?','',b)[:-1]
                if sa=='(': n='('+n+')'
            else: n=None
            if n and n!=b: D.append(('AYRAÇ',a[:40]+' | '+b[:40]+' → '+n[:40]+' … '+n[-25:])); y[j]=b=n
        elif b.endswith('}') and b.count('}')>b.count('{') and '}' not in a:
            D.append(('AYRAÇ',a[-30:]+' | '+b[-30:]+' → son } silindi')); y[j]=b=b[:-1]
        if b[:1]=='(' and a[:1] not in ES and b.count('(')==a.count('(')+1 and b.count(')')==a.count(')')+1:
            d=0
            for q,h in enumerate(b):
                d+=(h=='(')-(h==')')
                if d==0: break
            n=b[1:q]+b[q+1:]; D.append(('AYRAÇ',a[:40]+' | '+b[:30]+' → '+n[:40]+' … '+n[-40:])); y[j]=b=n
        # 3) son nokta
        if i==len(x)-1 or j==len(y)-1:
            if i!=len(x)-1 or j!=len(y)-1: continue
            if sonra_tr and (not re.match(r'\W*[A-ZÇĞİÖŞÜÂ]',sonra_tr) or not re.match(r'\W*[A-ZÇĞİÖŞÜÂ]',sonra_id)): continue
        elif ar(y[j+1]) or re.match(r'[a-z]',y[j+1]): continue
        if j+1<len(y) and i+1<len(x) and a.endswith(':') and re.search(r'[A-Za-zÀ-ɏ]$',b) and re.match(r'["“]?[A-Z]',y[j+1]) and not re.search(r'\b(?:yang|dan|ayat|kata|kalimat|bahwa|kepada|dengan|pun)$',b):
            D.append(('İKİ NOKTA',a[-40:]+' | '+b[-60:]+' ¶ '+y[j+1][:40])); y[j]=b+':'; continue
        m=NT.search(a) if len(a)>=25 else None
        if m and re.search(r'[A-Za-zÀ-ɏ]$',b) and not re.search(r'\((?:R|A|K|S)\.[^()]{0,12}\)\W*$',a) and not re.search(r'\b(?:yang|dan|awal|akhir|surah|ayat|kata|kalimat|dengan|pada|pun|itu:|bahwa)$',b):
            D.append(('NOKTA',a[-40:]+' | '+b[-50:])); y[j]=b+m.group(0)[0]
    return '\n\n'.join(y),D
def elle(kod,sayfa,t,_c={}):
    if 'v' not in _c:
        f=CAL+'/elle.json'; _c['v']=collections.defaultdict(list)
        for k,s,a,b in (json.load(open(f)) if os.path.exists(f) else []): _c['v'][k,s].append((a,b))
    for a,b in _c['v'].get((kod,sayfa),[]):
        assert t.count(a)==1,('elle.json',kod,sayfa,a,t.count(a)); t=t.replace(a,b)
    return t
def kitap_uydur(kod,S,pg,ek=(),D=None):
    P=[p for p in S if p['metin'].strip()]; R=dict(pg)
    ilk=lambda t:next((l.strip() for l in t.split('\n') if l.strip()),'')
    for n,p in enumerate(P):
        s=p['sayfa']
        if s in ek or s not in pg: continue
        q=P[n+1] if n+1<len(P) else None
        t,d=uydur(p['metin'],pg[s],ilk(q['metin']) if q else '',ilk(pg.get(q['sayfa'],'')) if q else '')
        R[s]=elle(kod,s,t)
        if D is not None: D+=[(kod,s)+u for u in d]
    return R
T=M=S=None
def _is(b):
    from birlestir import kitap_kur
    D=[]; pg,ek=kitap_kur(b,T,M); kitap_uydur(b,S[b],pg,ek,D); return D
if __name__=='__main__':
    from birlestir import yukle
    from multiprocessing import Pool
    T,M=yukle(); S=sayfalar()
    with Pool(4) as p: D=[d for x in p.map(_is,[k['kod'] for k in kitaplar()],1) for d in x]
    print(collections.Counter(d[2] for d in D))
    for d in D: print(*d,sep=' | ')
