"""Yarım cümle olan (başı ya da sonu cümle sınırına denk gelmeyen) parçaların, birden çok farklı bağlamda kullanıldığı yerleri
komşularıyla birlikte baglam/NN.txt dosyalarına yazar: baglam.py <dosya sayısı>"""
import re,collections,sys,functools
from ekyeri import *
import birlestir as B
T,M=yukle(); C=collections.OrderedDict()
_n=functools.lru_cache(None)(norm2); _td=functools.lru_cache(None)(trdilim)
def txt(e): return e['metin'] if e['t']=='sep' else ''.join((e['j'][k-1] if k else '')+_td(*p) for k,p in enumerate(e['p']))
def idt(e): return e['metin'] if e['t']=='sep' else temiz(''.join((e['j'][k-1] if k else '')+B.dilim_duzelt(B.dilim(*p,T)[0],*p,k==0,k==len(e['p'])-1) for k,p in enumerate(e['p'])))
def ar(e): 
    n=[0]
    def f(m): n[0]+=1; return '⟪'+e['ar'][n[0]-1][0][:60]+'⟫' if n[0]<=len(e['ar']) else m.group(0)
    return f
def bic(e,s): return re.sub(r'⟦A\d+⟧|§',ar(e),s).replace('\n','⏎') if e['t']!='sep' else s
def key(e): return '' if e is None else (e['metin'] if e['t']=='sep' else _n(txt(e)))
def ISIM_(t): return all(re.match(r"[\W\d]*(?:[A-ZÇĞİÖŞÜÂÎÛ]|$)",w) or w in('ve','ile') for w in t.split())
def yarim(e):
    if e is None or e['t']=='sep': return False
    t=txt(e).strip(); 
    if len(t)<60 and ISIM_(t) and t not in('Yalnız','Amma','Madem','Çünki','Fakat','Başta','Binaenaleyh','Sure-i','Âyet-i','Hasta','Demek','Zira','Evet','İşte','Hem','Hattâ','Eğer','Meselâ','Halbuki'): return False
    bas=re.match(r'[\W_]*[a-zçğışöüâîû]',re.sub(r'^\s*(?:⟦A\d+⟧|§)\s*','§ ',t)) is not None or t[:1] in '§⟦'
    son=not re.search(r'(?:[.!?…]["”»)\]}*]*|⟦A\d+⟧|§)$',t)
    return bas or son
BS={}
for b,es in PLAN.items():
    c=0
    for j,e in enumerate(es):
        if e['sayfa'] and e['sayfa'][0][0]==0: c=e['sayfa'][0][1]
        BS[b,j]=c
        if e['sayfa']: c=e['sayfa'][-1][1]
for b,es in PLAN.items():
    for j,e in enumerate(es):
        if not yarim(e): continue
        pv=es[j-1] if j else None; nx=es[j+1] if j+1<len(es) else None
        C.setdefault(tuple(map(tuple,e['p'])),collections.OrderedDict()).setdefault((key(pv)[-60:],key(nx)[:60]),[]).append((b,j))
X=[]
for k,v in C.items():
    if len(v)<2: continue
    b,j=next(iter(v.values()))[0]; e=PLAN[b][j]; t=txt(e); o=idt(e)
    s='### PARÇA %s\nTR: %s\nID: %s\n'%(' + '.join('%d,%d,%d'%p for p in k),bic(e,t if len(t)<700 else t[:330]+' … '+t[-330:]),bic(e,o if len(o)<800 else o[:380]+' … '+o[-380:]))
    for i,(kk,L) in enumerate(v.items(),1):
        b,j=L[0]; es=PLAN[b]; pv=es[j-1] if j else None; nx=es[j+1] if j+1<len(es) else None
        s+=' BAĞLAM %d (%s)\n   önce TR: %s\n   önce ID: %s\n   sonra TR: %s\n   sonra ID: %s\n'%(i,', '.join('%s:%d'%(x,BS[x,y]) for x,y in L),*(('…'+bic(pv,txt(pv))[-170:],'…'+bic(pv,idt(pv))[-190:]) if pv else ('-','-')),*((bic(nx,txt(nx))[:170]+'…',bic(nx,idt(nx))[:190]+'…') if nx else ('-','-')))
    X.append(s)
G=int(sys.argv[1]); tot=sum(map(len,X)); os.makedirs(CAL+'/baglam',exist_ok=True); g=[]; c=0; k=1; print(len(X),'parça',tot)
for x in X:
    g.append(x); c+=len(x)
    if c>tot/G and k<G: open(CAL+'/baglam/%02d.txt'%k,'w').write('\n'.join(g)); print(k,len(g),c); g=[]; c=0; k+=1
open(CAL+'/baglam/%02d.txt'%k,'w').write('\n'.join(g)); print(k,len(g),c)
