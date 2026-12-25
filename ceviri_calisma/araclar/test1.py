from ortak import *
import glob,random
K={k['kod']:k for k in kitaplar()}
S=sayfalar(); tot=0
hist=collections.Counter()
for b,ps in S.items():
    f=json.load(open(KOK+'/'+K[b]['klasor']+'/fihrist.json'))
    bl=bloklar(ps,[x['baslik'] for x in f])
    # doğrulama: karakter korunumu
    a=''.join(re.sub(r'\s','',p['metin']) for p in ps)
    def back(x):
        t=x['metin']
        for i,(ar,m) in enumerate(x['ar'],1): t=t.replace('⟦A%d⟧'%i,ar+('[Meali:'+m+']' if m is not None else ''),1)
        return re.sub(r'\s','',t)
    c=''.join(back(x) for x in bl)
    if a!=c:
        i=next((i for i in range(min(len(a),len(c))) if a[i]!=c[i]),-1)
        print('FARK',b,len(a),len(c),a[max(0,i-60):i+60],'<<>>',c[max(0,i-60):i+60])
    tot+=len(bl); L=max(len(x['metin']) for x in bl)
    print(b,len(bl),L,end='; ')
    if b in('sozler','kastamonu','elhuccet'):
        json.dump(bl,open('/tmp/claude-0/s/228844368510/scratchpad/bl_%s.json'%b,'w'),ensure_ascii=False,indent=0)
print(tot)
