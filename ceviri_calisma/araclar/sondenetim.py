"""Yazılmış endonezyaca/ klasörünü Türkçe aslıyla karşılaştırır: sayfa, dosya, Arapça, işaret artığı, dosyalar arası tutarlılık."""
import json,re,os,collections
from multiprocessing import Pool
K=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(K)
AR=re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+')
oku=lambda f:{(x['kitap_kodu'],x['sayfa']):x for x in map(json.loads,open(f,encoding='utf-8'))}
def dizin(d):
    e=[];n=0;o='endonezyaca/'+d; kod=re.sub(r'^\d+_','',os.path.basename(d))
    for r,_,fs in os.walk(d):
        for q in fs:
            n+=1
            if not os.path.exists('endonezyaca/%s/%s'%(r,q)): e.append('eksik %s/%s'%(r,q))
    for x in map(json.loads,open('%s/%s.jsonl'%(o,kod),encoding='utf-8')):
        t=open('%s/sayfalar/%04d.txt'%(o,int(x['sayfa'])),encoding='utf-8').read().split('-'*40+'\n',1)[1]
        if t.strip()!=x['metin'].strip(): e.append('sayfa dosyası farklı %s:%s'%(kod,x['sayfa']))
    return n,e
if __name__=='__main__':
    a=oku('tum_sayfalar.jsonl'); b=oku('endonezyaca/tum_sayfalar.jsonl')
    print('sayfa',len(a),len(b),'anahtar aynı',a.keys()==b.keys())
    print('boş kalan',[k for k in b if a[k]['metin'].strip() and not b[k]['metin'].strip()])
    say=lambda s:collections.Counter(AR.findall(s))
    f=[k for k in b if say(a[k]['metin'])!=say(b[k]['metin'])]; print('Arapçası farklı sayfa',len(f),f[:10])
    ta,tb=collections.Counter(),collections.Counter()
    for k in a:
        for d,t in((a,ta),(b,tb)):
            for w,c in say(d[k]['metin']).items(): t[k[0],w]+=c
    print('kitap toplamında Arapça farkı',len((ta-tb)+(tb-ta)))
    print('işaret artığı',[k for k in b if re.search(r'\[Meali|⟦|⟧|@@|§',b[k]['metin'])])
    print('aynen Türkçe kalan',[k for k in b if len(a[k]['metin'])>150 and AR.sub('',a[k]['metin'])==AR.sub('',b[k]['metin']) and re.search(r'[^\W\d_]{2,}',AR.sub(' ',b[k]['metin']))])
    print('oran dışı',[(k,round(len(b[k]['metin'])/len(a[k]['metin']),2)) for k in b if len(a[k]['metin'])>400 and not .8<len(b[k]['metin'])/len(a[k]['metin'])<1.75][:20])
    ds=[g+'/'+d for g in('buyuk_kitaplar','kucuk_kitaplar') for d in sorted(os.listdir(g)) if os.path.isdir(g+'/'+d)]
    with Pool(4) as p: R=p.map(dizin,ds)
    e=[y for _,x in R for y in x]; print('kitap',len(ds),'dosya',sum(n for n,_ in R),'sorun',len(e),e[:8])
