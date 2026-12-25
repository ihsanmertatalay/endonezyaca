from ortak import *
import random
random.seed(5)
K={k['kod']:k for k in kitaplar()}
S=sayfalar()
nj=[];js=[];jn=[]
for b in ['sozler','mektubat','lemalar','sualar','tarihce','barla','isarat']:
    f=json.load(open(KOK+'/'+K[b]['klasor']+'/fihrist.json'))
    bl=bloklar(S[b],[x['baslik'] for x in f])
    for i,(x,y) in enumerate(zip(bl,bl[1:])):
        for pos,s in y['sayfa']:
            if pos==0 and not x['sep'] and not y['sep'] and x['metin'][-1] not in '.!?:"”)]}…⟧': nj.append((b,s,x['metin'][-60:],y['metin'][:60]))
            elif pos>0: js.append((b,s,y['metin'][pos-50:pos],y['metin'][pos:pos+50]))
        if '\n' in y['metin']: jn.append((b,y['metin'][:300]))
print(len(nj),len(js),len(jn))
for x in random.sample(nj,25): print(x)
print('---')
for x in random.sample(js,12): print(x)
print('---')
for x in random.sample(jn,12): print(x)
