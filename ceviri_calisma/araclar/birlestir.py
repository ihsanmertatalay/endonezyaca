"""Çevrilen birimlerden endonezyaca/ altındaki sayfaları kurar. birlestir.py [--sina] [kitap...]"""
from ortak import *
import sys,glob
from denetle import oku,P
U=json.load(open(CAL+'/birimler.json')); PLAN=json.load(open(CAL+'/plan.json'))
CIK=KOK+'/endonezyaca'
def yukle(sina=False):
    T={}
    if sina:
        from parca import goster
        return {**{u['id']:goster(u,False) for u in U},'_elle':False},{m:m for m in json.load(open(CAL+'/mealler.json'))}
    M={}; ML=json.load(open(CAL+'/mealler.json'))
    bit=None
    if '--biten' in sys.argv:
        from denetlenen import bitenler; bit=bitenler()
    for f in sorted(glob.glob(P+'/*.id.txt')):
        if bit is not None and os.path.basename(f)[:-7] not in bit: continue
        d,_=oku(f)
        for k,v in d.items():
            if not v or k[0]=='F': continue
            if k[0]=='M': M[ML[int(k[1:])]]=v
            else: T[int(k)]=v
    return T,M
DE=CAL+'/dilim_elle.json'
DILIM={tuple(k):t for k,t in json.load(open(DE))} if os.path.exists(DE) else {}
def dilim(uid,a,b,T):
    """birimin [a,b) kaynak ofset aralığına düşen çeviri; içteki işaretler ⟦cN⟧ kalır.
    Cümle ortasından kesilen ve kendi başına aslını karşılamayan parçaların çevirisi dilim_elle.json'dadır."""
    if (uid,a,b) in DILIM and T.get('_elle',True): return DILIM[uid,a,b],{o:i for i,o in enumerate(U[uid]['marks'],1)}
    u=U[uid]; t=T[uid]; mk={o:i for i,o in enumerate(u['marks'],1)}
    s=0 if a==0 or a not in mk else re.search(r'⟦c%d⟧'%mk[a],t).start()
    e=len(t) if b not in mk else re.search(r'⟦c%d⟧'%mk[b],t).start()
    return t[s:e],mk
NOK=re.compile(r'([.!?…:;,])["”»)\]}]*\s*$')
def dilim_duzelt(t,uid,a,b,ilk,son):
    """paragraf bir birimin ortasından başlıyor/bitiyorsa baş harf ve son noktalama aslına uydurulur"""
    m=U[uid]['metin']; tk=toks(m)
    if ilk and a>0:
        if not re.match(r'[:;,]',m[tk[a][1]:].lstrip()): t=re.sub(r'^((?:\s|⟦c\d+⟧)*)[:;,]\s*',r'\1',t)
        k=m[tk[a][1]:]; k=re.sub(r'^[^\w⟦]+','',k); once=re.sub(r'(\s|⟦c\d+⟧)+$','',m[:tk[a][1]])
        x=re.match(r'((?:\s|⟦c\d+⟧|["“(\-—{])*)([a-zâîû])',t)
        if x and k[:1].isupper() and re.search(r'[.!?:…*]\W*$',once): t=x.group(1)+x.group(2).upper()+t[x.end():]
    if son and b<len(tk):
        k=m[:tk[b][1]].rstrip(); k=re.sub(r'⟦c\d+⟧\s*$','',k).rstrip(); y=re.search(r'([.!?:…])["”)]*$',k)
        u=re.sub(r'(\s|⟦c\d+⟧)+$','',t)
        if y and not re.search(r'(?:[.!?:…]["”»)\]}]*|⟦A\d+⟧)$',u): t=(re.sub(r'[,;]("+)$',lambda m:y.group(1)+m.group(1),u) if re.search(r'[,;]"+$',u) else re.sub(r'[,;]$','',u)+y.group(1))+t[len(u):]
    return t
def blok(e,T,M,meal_etiket='Artinya'):
    """-> metin, sayfa işaretleri ⟦Pn⟧ ile; None: eksik"""
    if e['t']=='sep': 
        m=e['metin']; 
        return ('⟦P%d⟧'%e['sayfa'][0][1] if e['sayfa'] else '')+m, True
    if any(p[0] not in T for p in e['p']): return None,False
    tam=True; out='';ofs=0;ai=0; pg=[(o,s) for o,s in e['sayfa']]
    for k,(uid,a,b) in enumerate(e['p']):
        t,mk=dilim(uid,a,b,T)
        t=dilim_duzelt(t,uid,a,b,k==0,k==len(e['p'])-1)
        # sayfa başları
        for o,s in pg:
            uo=o-ofs+a
            if o==0 and k==0: t='⟦P%d⟧'%s+t
            elif ofs<=o<ofs+(b-a):
                if uo==a: t='⟦P%d⟧'%s+t
                elif uo in mk: t=t.replace('⟦c%d⟧'%mk[uo],'⟦P%d⟧'%s)
                else: raise Exception('işaret yok %s %s'%(uid,uo))
        t=re.sub(r'[ ]?⟦c\d+⟧[ ]?',lambda m:' ' if ' ' in m.group(0) else '',t)
        # Arapça
        tk=toks(U[uid]['metin']); once=sum(1 for w,_ in tk[:a] if w=='§'); ic=sum(1 for w,_ in tk[a:b] if w=='§')
        def f(m):
            nonlocal tam
            j=int(m.group(1))-1-once+ai
            ar,ml=e['ar'][j]
            if ml is None: return ar
            if ml=='': return ar+' [%s: ]'%meal_etiket
            if ml not in M: tam=False; return ar+' [%s: ⟨eksik⟩]'%meal_etiket
            return ar+' [%s: %s]'%(meal_etiket,M[ml])
        t=re.sub(r'⟦A(\d+)⟧',f,t); ai+=ic
        if k>0: out=out.rstrip()+e['j'][k-1]
        out+=t.strip(); ofs+=b-a
    return out,tam
def kitap_kur(b,T,M,et='Artinya'):
    """-> {sayfa: metin}, eksik sayfa kümesi"""
    pages=collections.OrderedDict(); eksik=set(); cur=None
    for e in PLAN[b]:
        r,tam=blok(e,T,M,et)
        if r is None:
            for o,s in e['sayfa']:
                if o>0 and cur is not None: eksik.add(cur)
                cur=s; pages.setdefault(s,[])
            eksik.add(cur); 
            if e['sayfa'] and e['sayfa'][0][0]>0: pass
            continue
        parts=re.split(r'⟦P(\d+)⟧',r)
        for i in range(0,len(parts),2):
            if i>0: cur=int(parts[i-1]); pages.setdefault(cur,[])
            for l in parts[i].split('\n'):
                l=re.sub(r'[ \t]+',' ',l).strip()
                if l: pages[cur].append(l)
            if not tam: eksik.add(cur)
    return {s:'\n\n'.join(v) for s,v in pages.items()},eksik
_G={}
def _sina(b):
    T,M,S=_G['T'],_G['M'],_G['S']; C=[]; n=0; pg,ek=kitap_kur(b,T,M,'Meali'); assert not ek,(b,list(ek)[:5])
    for p in S[b]:
        n+=1; q=pg.get(p['sayfa'],''); a=norm2(re.sub('[%s]'%ARC,'',p['metin'])); c=norm2(re.sub('[%s]'%ARC,'',q))
        if ''.join(AR.findall(p['metin']))!=''.join(AR.findall(q)): C.append(('ARAPÇA',b,p['sayfa'],''))
        if a!=c:
            x=a.split();y=c.split()
            if abs(len(x)-len(y))>3 or sum(1 for i,j in zip(x,y) if i!=j)>6:
                i=next((i for i in range(min(len(x),len(y))) if x[i]!=y[i]),min(len(x),len(y))); C.append(('FARK',b,p['sayfa'],'%s | %s'%(' '.join(x[max(0,i-4):i+6]),' '.join(y[max(0,i-4):i+6]))))
    return n,C
def main():
    from multiprocessing import Pool
    sina='--sina' in sys.argv; ks=[a for a in sys.argv[1:] if not a.startswith('--')] or list(PLAN)
    T,M=yukle(sina); _G.update(T=T,M=M,S=sayfalar())
    if sina:
        with Pool(4) as p: R=p.map(_sina,ks,1)
        C=[c for _,x in R for c in x]; print(*[' '.join(map(str,c)) for c in C if c[0]=='ARAPÇA'],sep='\n'); print(*[' '.join(map(str,c)) for c in C if c[0]=='FARK'][:8],sep='\n')
        print('sayfa',sum(n for n,_ in R),'belirgin farklı',sum(c[0]=='FARK' for c in C),'Arapça farkı',sum(c[0]=='ARAPÇA' for c in C)); return
    return T,M
if __name__=='__main__': main()
