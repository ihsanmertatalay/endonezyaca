"""Aynı paragrafta buluşan ayrı birimlerin birleşme yerleri. ekyeri.py [--yaz] : şüpheli (cümle ortası) ekleri listeler / parçalara böler"""
from ortak import *
import sys
from birlestir import yukle,dilim
from parca import U
PLAN=json.load(open(CAL+'/plan.json'))
KAP=re.compile(r'(?:[.!?…:]|⟦A\d+⟧)["”»)\]}]*\s*$')
def temiz(t): return re.sub(r'[ ]?⟦c\d+⟧[ ]?',lambda m:' ' if ' ' in m.group(0) else '',t).strip()
def trdilim(uid,a,b):
    m=U[uid]['metin']; tk=toks(m); 
    s=0 if a==0 else tk[a][1]; e=len(m) if b>=len(tk) else tk[b][1]
    return m[s:e].strip()
def ekler():
    J=collections.OrderedDict()
    for b,es in PLAN.items():
        for e in es:
            if e['t']=='sep': continue
            for i in range(1,len(e['p'])): J.setdefault((tuple(e['p'][i-1]),tuple(e['p'][i]),e['j'][i-1]),[]).append(b)
    return J
if __name__=='__main__':
    T,M=yukle(); sup=[];tam=0;ek=0
    for (x,y,j),bs in ekler().items():
        if x[0] not in T or y[0] not in T: ek+=1; continue
        tl,tr=trdilim(*x),trdilim(*y); il,ir=temiz(dilim(*x,T)[0]),temiz(dilim(*y,T)[0])
        c=lambda s:(bool(KAP.search(s)))
        if c(tl) and c(il) and not ir[:1].islower() and not tr[:1].islower(): tam+=1; continue
        sup.append((x,y,j,bs,tl,tr,il,ir))
    print('cümle sınırında',tam,'cümle ortasında/şüpheli',len(sup),'çevirisi eksik',ek)
    if '--goster' in sys.argv:
        for x,y,j,bs,tl,tr,il,ir in sup[:int(sys.argv[-1])]: print('##',bs,x,y,'\nTR …%s ‖ %s…\nID …%s ‖ %s…'%(tl[-130:],tr[:130],il[-150:],ir[:150]))
