"""Aslında karşılığı olmayan ekleme şüphelerini sayar."""
from parca import *
from birlestir import yukle
T,M=yukle(); ix={u['id']:u for u in U}
def say(r,s,f=re.I): return len(re.findall(r,s,f))
R=collections.defaultdict(list)
for i,t in T.items():
    if not isinstance(i,int): continue
    s=ix[i]['metin']; t=re.sub(r'⟦[^⟧]*⟧','',t)
    for ad,ri,rt in (('parantez',r'\(',r'\('),('köşeli',r'\[',r'\['),
        ('SAW',r'\bSAW\b',r'A\.? ?S\.? ?M|\(A\. ?M|Aleyhi?s?-?s?al|Aleyhis|Sall|\(S\.? ?A|Aleyhi Ef|Aleyhi Ve|Aleyhi Ek|Vessel|\(asm|aleyhi'),
        ('Ilahi',r'\bIlahi',r'[iİI][lL][aâA][hH]|ilahî|Hakk|Allah|Sübhan|Rabban|Rahman|Samedan|Lahut|lâhut'),
        ('ra',r'\br\.a\.|radhiyallahu',r'\(R\.? ?A|Rad[ıi]yall|\(ra'),
        ('as',r'\ba\.s\.|alaihissalam',r'A\.? ?S|Aleyhi|aleyhi'),
        ('yaitu/yakni',r'\byakni\b|\bmaksudnya\b',r'\byani\b|demek|ki|:|-'),):
        a,b=say(ri,t),say(rt,s,0 if ad in('SAW','ra','as') else re.I)
        if a>b: R[ad].append((i,a,b))
for k,v in R.items(): print(k,len(v),v[:14])
json.dump(R,open('/tmp/claude-0/s/228844368510/scratchpad/ekleme.json','w'))
