import sys,glob,re,collections; sys.argv=['x']
from parca import *
from birlestir import yukle
from denetle import oku
from denetlenen import bitenler
bt=bitenler(); T,M=yukle(); H=set(); tr={os.path.basename(f)[:-7] for f in glob.glob(P+'/*.tr.txt')}
for a in bt:
    if os.path.exists(P+'/'+a+'.id.txt'): H|={int(k) for k in oku(P+'/'+a+'.id.txt')[0] if k.isdigit()}
VAR={int(m) for f in glob.glob(P+'/*_u[0-9][0-9].tr.txt') for m in re.findall(r'^@@(\d+)$',open(f).read(),re.M)}
print('parça',len(tr),'denetimi biten',len(bt&tr),'taslağı olan',sum(os.path.exists(P+'/'+a+'.id.txt') for a in tr))
c=collections.Counter(re.sub(r'_u?\d+$','',a) for a in tr-bt); print('kalan',sorted(c.items()))
h=collections.Counter();n=0
for u in U:
    if not yeni_mi(u) and u['id'] not in VAR and u['id'] not in T:
        if all(x in H for x in u['refs']): h[u['kitap']]+=boy(u)
        else: n+=boy(u)
print('uyarlanmaya hazır',sum(h.values()),h.most_common(),'\nhazır değil',n)
