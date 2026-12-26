"""Bir birimin yalnız bir parçasını taşıyan paragraflar: dilimin çeviride baş ve sonu doğru mu?"""
from ekyeri import *
if __name__=='__main__':
    T,M=yukle(); D=collections.OrderedDict()
    for b,es in PLAN.items():
        for e in es:
            if e['t']=='sep': continue
            n=len(e['p'])
            for i,p in enumerate(e['p']):
                L=len(toks(U[p[0]]['metin'])); 
                if (p[1]>0 and i==0) or (p[2]<L and i==n-1): D.setdefault(tuple(p),[]).append(b)
    r=[]
    for p,bs in D.items():
        if p[0] not in T: continue
        try: dilim(*p,T)
        except AttributeError: print('işaret henüz yok',p,bs); continue
        t=trdilim(*p); i=temiz(dilim(*p,T)[0]); L=len(toks(U[p[0]]['metin'])); kod=''
        if p[1]>0 and t[:1].isupper() and i[:1].islower(): kod+='B'
        if p[2]<L and KAP.search(t) and not KAP.search(i): kod+='S'
        if p[2]<L and KAP.search(i) and not KAP.search(t): kod+='s'
        o=len(i)/max(1,len(t))
        if (len(t)>60 and not .7<o<1.9): kod+='O'
        r.append((kod,p,bs,t,i))
    print('dilim',len(D),collections.Counter(x[0] for x in r))
    for k,p,bs,t,i in r:
        if k and '--goster' in sys.argv: print('##',k,bs,p,'\nTR %s … %s\nID %s … %s'%(t[:110],t[-90:],i[:120],i[-110:]))
