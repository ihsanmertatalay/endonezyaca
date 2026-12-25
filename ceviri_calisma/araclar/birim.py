"""Tekrarları bul: tüm kitaplar -> benzersiz çeviri birimleri (birimler.json) + kitap planları (plan.json)."""
from ortak import *
from difflib import SequenceMatcher
import sys
N=5
def fold(ts):
    s=''.join(ts); s=s.replace('u','i').replace('y','')
    s=re.sub(r'(.)\1+',r'\1',s)
    return s.replace('t','d').replace('p','b').replace('k','g').replace('q','g')
HON={'am','asm','aleyhissalatuvesselam','aleyhissalatu','vesselam','aleyhisselam'}
def trivial(a,b):
    if '§' in a or '§' in b: return False
    if fold(a)==fold(b): return True
    if a and b and set(a)<=HON and set(b)<=HON: return True
    return False
def main():
    K={k['kod']:k for k in kitaplar()}; S=sayfalar(); BAS={}
    T=[];U=[]      # T: kanonik akış token; TU: (birim, ofset)
    TU=[]; idx={}; kisa={}
    plan=collections.OrderedDict(); stat={}
    for b,ps in S.items():
        f=json.load(open(KOK+'/'+K[b]['klasor']+'/fihrist.json'))
        BS={norm2(x['baslik']) for x in f}; bl=bloklar(ps,[x['baslik'] for x in f]); pl=[]; st=collections.Counter(); lastend=-1
        for x in bl:
            if x['sep']: pl.append({'t':'sep','metin':x['metin'],'sayfa':x['sayfa']}); continue
            tk=toks(x['metin']); q=[w for w,_ in tk]; n=len(q); L=len(x['metin'])
            def newunit(refs,sc=0):
                uid=len(U); U.append({'id':uid,'kitap':b,'metin':x['metin'],'ar':x['ar'],'marks':set(),'refs':refs,'sc':round(sc,3),'bas':norm2(x['metin']) in BS})
                base=len(T); T.extend(q); TU.extend((uid,i) for i in range(n))
                for i in range(n-N+1):
                    k=tuple(q[i:i+N]); v=idx.setdefault(k,[])
                    if len(v)<8: v.append(base+i)
                kisa.setdefault((tuple(q),''.join(x['metin'].split())[-1:],x['metin'].isupper()) ,uid)
                marks=[]
                for pos,s in x['sayfa']:
                    o=next((i for i,(w,p) in enumerate(tk) if p>=pos),n)
                    if o>0: U[uid]['marks'].add(o)
                    marks.append((o,s))
                pl.append({'t':'u','p':[(uid,0,n)],'ar':x['ar'],'sayfa':marks})
                return uid
            key=(tuple(q),''.join(x['metin'].split())[-1:],x['metin'].isupper())
            if key in kisa:
                uid=kisa[key]; marks=[]
                for pos,s in x['sayfa']:
                    o=next((i for i,(w,p) in enumerate(tk) if p>=pos),n)
                    if o>0: U[uid]['marks'].add(o)
                    marks.append((o,s))
                pl.append({'t':'k','p':[(uid,0,n)],'ar':x['ar'],'sayfa':marks}); st['copy']+=L; st['ncopy']+=1; continue
            if n<N+1: newunit([]); st['new']+=L; st['nnew']+=1; continue
            votes=collections.Counter()
            for i in range(n-N+1):
                for p in idx.get(tuple(q[i:i+N]),()): votes[(p-i)//12]+=1
            if not votes: newunit([]); st['new']+=L; st['nnew']+=1; continue
            best=None; seen=set()
            for d,_ in votes.most_common(4):
                if any(abs(d-e)<=1 for e in seen): continue
                seen.add(d)
                lo=max(0,d*12-15); hi=min(len(T),d*12+n+int(n*.1)+30)
                sm=SequenceMatcher(None,T[lo:hi],q,autojunk=False); mb=[m for m in sm.get_matching_blocks() if m.size]
                # uçtaki rastgele kısa eşleşmeleri at
                core=[m for m in mb if m.size>=3]
                if not core: continue
                a0=core[0].a-core[0].b; mb=[m for m in mb if core[0].a<=m.a<=core[-1].a or (abs((m.a-m.b)-a0)<=4 and m.a<core[0].a) or (m.a>core[-1].a and abs((m.a-m.b)-(core[-1].a-core[-1].b))<=4)]
                sc=sum(m.size for m in mb)/n
                if best is None or sc>best[0]: best=(sc,lo,mb)
                if sc==1 : break
            if best is None or best[0]<0.35: newunit([]); st['new']+=L; st['nnew']+=1; continue
            sc,lo,mb=best
            # aralık ve fark sınıflaması
            s=lo+mb[0].a-mb[0].b; ok=True
            if mb[0].b>0:
                s=max(s,0); 
                if not trivial(T[s:lo+mb[0].a],q[:mb[0].b]): ok=False
            else: s=lo+mb[0].a
            e=lo+mb[-1].a+mb[-1].size; tail=n-(mb[-1].b+mb[-1].size)
            if tail:
                if e+tail<=len(T) and trivial(T[e:e+tail],q[n-tail:]): e+=tail
                else: ok=False
            if ok:
                for m1,m2 in zip(mb,mb[1:]):
                    x1=T[lo+m1.a+m1.size:lo+m2.a]; x2=q[m1.b+m1.size:m2.b]
                    if (x1 or x2) and not trivial(x1,x2): ok=False;break
            if ok:
                # q ofseti -> T ofseti
                mp={}
                for m in mb:
                    for t in range(m.size): mp[m.b+t]=lo+m.a+t
                def g(o):
                    while o<n and o not in mp: o+=1
                    return mp[o] if o<n else e
                pcs=[];t=s
                while t<e:
                    u,o=TU[t]; ln=len(toks(U[u]['metin'])); end=min(e,t+(ln-o)); pcs.append((u,o,o+end-t))
                    if o>0: U[u]['marks'].add(o)
                    if o+end-t<ln: U[u]['marks'].add(o+end-t)
                    t=end
                marks=[]
                for pos,sy in x['sayfa']:
                    o=next((i for i,(w,p) in enumerate(tk) if p>=pos),n)
                    if o==0: marks.append((0,sy)); continue
                    to=g(o)
                    if to<e:
                        u,uo=TU[to]
                        if uo>0: U[u]['marks'].add(uo)
                    marks.append((to-s,sy))
                inv={v:k_ for k_,v in mp.items()}; jn=[]
                tt=s
                for u,a,b_ in pcs[:-1]:
                    tt+=b_-a; r=tt
                    while r not in inv and r<e: r+=1
                    qi=inv.get(r)
                    jn.append('\n' if qi is None or qi==0 or '\n' in x['metin'][tk[qi-1][1]:tk[qi][1]] else ' ')
                pl.append({'t':'k','j':jn,'p':pcs,'ar':x['ar'],'sayfa':marks}); st['copy']+=L; st['ncopy']+=1
                if len(pcs)>1: st['multi']+=1
                if pcs[0][1]>0 or pcs[-1][2]<len(toks(U[pcs[-1][0]]['metin'])): st['slice']+=1
            else:
                refs=[]
                for m in mb:
                    for t in range(m.size):
                        u=TU[lo+m.a+t][0]
                        if u not in refs: refs.append(u)
                newunit(refs,sc)
                if sc>=0.35: st['adapt']+=L; st['nadapt']+=1; st['adapt_hi' if sc>.9 else 'adapt_lo']+=L
        plan[b]=pl; stat[b]=st; print(b,dict(st),flush=True)
    tot=collections.Counter()
    for s in stat.values(): tot+=s
    print(tot); print('birim',len(U),'isaret',sum(len(u['marks']) for u in U))
    for u in U: u['marks']=sorted(u['marks'])
    json.dump(U,open(CAL+'/birimler.json','w'),ensure_ascii=False,separators=(',',':'))
    json.dump(plan,open(CAL+'/plan.json','w'),ensure_ascii=False,separators=(',',':'))
if __name__=="__main__": main()
