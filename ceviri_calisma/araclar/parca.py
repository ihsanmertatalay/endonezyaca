"""Çeviri parçalarını yazar. kullanım: parca.py meal | parca.py yeni <kitap...> | parca.py uyarla <ad> <kitap...>"""
from ortak import *
import sys
P=CAL+'/parcalar'; os.makedirs(P,exist_ok=True)
U=json.load(open(CAL+'/birimler.json')); PLAN=json.load(open(CAL+'/plan.json'))
HI=0.9
def isaret_konum(u):
    """marks -> [(karakter_konumu, c_no)]"""
    tk=toks(u['metin']); r=[]
    for i,o in enumerate(u['marks'],1):
        p=tk[o][1] if o<len(tk) else len(u['metin'])
        while p>0 and not u['metin'][p-1].isspace() and not u['metin'][p-1].isalnum() and u['metin'][p-1] not in '⟧': p-=1
        r.append((p,i))
    return r
def goster(u,acik=True):
    m=u['metin']
    for p,i in reversed(isaret_konum(u)): m=m[:p]+'⟦c%d⟧'%i+m[p:]
    def f(k):
        a,ml=u['ar'][int(k.group(1))-1]
        return '⟦A%s: %s%s⟧'%(k.group(1),a,' [Meali: %s]'%ml if ml else '')
    return re.sub(r'⟦A(\d+)⟧',f,m) if acik else m
def boy(u): return len(re.sub(r'⟦A\d+⟧','',u['metin']))
def kisalt(s,n=260): s=s.replace('\n',' / '); return s if len(s)<=n else s[:n//2]+' … '+s[-n//2:]
def yeni_mi(u): return not(u['refs'] and u['sc']>=HI)
def akis(b):
    """kitaptaki blok akışı: ('u',uid) / ('x',metin)"""
    for e in PLAN[b]:
        if e['t']=='sep': continue
        uid=e['p'][0][0]
        if e['t']=='u' and yeni_mi(U[uid]) : yield 'u',uid
        else:
            yield 'x',' '.join(kisalt(goster(U[p[0]])) for p in e['p'])
def yeni(b,no):
    A=list(akis(b)); ch=[];cur=[];sz=0;HED=16000
    for i,(t,v) in enumerate(A):
        if t=='u':
            u=U[v]
            if cur and ((sz>HED*.62 and u['bas']) or sz+boy(u)>HED*1.12): ch.append(cur);cur=[];sz=0
            sz+=boy(u)
        cur.append(i)
    def cs(c): return sum(boy(U[A[i][1]]) for i in c if A[i][0]=='u')
    if cur:
        if ch and cs(cur)<HED*.3: ch[-1]+=cur
        else: ch.append(cur)
    ch=[c for c in ch if cs(c)>0]; ad=[]
    for n,c in enumerate(ch,1):
        nm='%s_%s_%03d'%(no,b,n); ad.append(nm)
        def ctx(rng): return '\n'.join('· '+kisalt(A[i][1] if A[i][0]=='x' else goster(U[A[i][1]]),420) for i in rng if 0<=i<len(A))
        out=['# PARÇA %s — kitap: %s'%(nm,b),'# --- ÖNCESİ (yalnız bağlam, çevrilmez) ---',ctx(range(c[0]-4,c[0])),'# --- ÇEVRİLECEK BİRİMLER ---']
        for i in c:
            t,v=A[i]
            if t=='x': out.append('# (bağlam, çevrilmez — başka yerde çevrildi): '+kisalt(v)); continue
            u=U[v]
            if u['refs']: out.append('# benzer birim: %s'%' '.join(map(str,u['refs'][:3])))
            out.append('@@%d'%v); out.append(goster(u))
        out+=['# --- SONRASI (yalnız bağlam, çevrilmez) ---',ctx(range(c[-1]+1,c[-1]+4))]
        open(P+'/'+nm+'.tr.txt','w').write('\n'.join(out)+'\n')
    return ad
def meal():
    seen=collections.OrderedDict()
    for b,pl in PLAN.items():
        for e in pl:
            for a,m in e.get('ar',[]):
                if m and m not in seen: seen[m]=a
    json.dump(list(seen),open(CAL+'/mealler.json','w'),ensure_ascii=False,indent=0)
    ch=[];cur=[];sz=0
    for i,(m,a) in enumerate(seen.items()):
        if sz+len(m)>9000: ch.append(cur);cur=[];sz=0
        cur.append((i,m,a)); sz+=len(m)
    ch.append(cur); ad=[]
    for n,c in enumerate(ch,1):
        nm='00_meal_%03d'%n; ad.append(nm)
        out=['# PARÇA %s — meal listesi. Her birim bağımsızdır; [Arapça] satırı yalnız bilgi içindir.'%nm]
        for i,m,a in c: out+=['# [Arapça] '+a.replace('\n',' '),'@@M%d'%i,m]
        open(P+'/'+nm+'.tr.txt','w').write('\n'.join(out)+'\n')
    return ad
if __name__=='__main__':
    NO={k['kod']:'%02d'%k['sira'] for k in kitaplar()}
    if sys.argv[1]=='meal': print(json.dumps(meal()))
    if sys.argv[1]=='yeni':
        r=[]
        for b in sys.argv[2:]: a=yeni(b,NO[b]); print(b,len(a),file=sys.stderr); r+=a
        print(json.dumps(r))
    if sys.argv[1]=='karma':   # az özgün birimi olan küçük kitaplar tek parçada: karma <ad> <kitap...>
        ad=sys.argv[2]; out=['# PARÇA %s — birkaç küçük kitaptan özgün birimler'%ad,'# --- ÇEVRİLECEK BİRİMLER ---']
        for b in sys.argv[3:]:
            A=list(akis(b)); goz=-1
            out.append('# ===== kitap: %s'%b)
            for i,(t,v) in enumerate(A):
                if t!='u': continue
                for j in range(max(goz+1,i-2),i):
                    if A[j][0]=='x': out.append('# (bağlam, çevrilmez): '+kisalt(A[j][1]))
                goz=i; u=U[v]
                if u['refs']: out.append('# benzer birim: %s'%' '.join(map(str,u['refs'][:3])))
                out+=['@@%d'%v,goster(u)]
                if i+1<len(A) and A[i+1][0]=='x': out.append('# (bağlam, çevrilmez): '+kisalt(A[i+1][1])); goz=i+1
        open(P+'/'+ad+'.tr.txt','w').write('\n'.join(out)+'\n'); print(ad)
