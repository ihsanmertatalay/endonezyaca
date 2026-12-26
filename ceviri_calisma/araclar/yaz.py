"""Çevirileri kitap yapısına yazar: endonezyaca/ (sayfalar/*.txt, <kod>.jsonl, <kod>_tam.md, fihrist.json, kitaplar.json, tum_sayfalar.jsonl).
yaz.py            hepsini yazar (eksik varsa yazmadan durur)
yaz.py --kontrol [--biten]  yazmadan (--biten: yalnız redaksiyonu bitmiş parçalarla) bütünlük raporu verir"""
from ortak import *
import sys
from birlestir import yukle,kitap_kur
from uydur import kitap_uydur,sarim
from fihrist import esle
HEDEF=KOK+'/endonezyaca'
def basliklar(T):
    s=esle(); kal=json.load(open(CAL+'/basliklar.json')); from denetle import oku
    f=CAL+'/parcalar/90_fihrist_001.id.txt'; F=oku(f)[0] if os.path.exists(f) else {}
    R={}
    for b,v in s.items():
        t=T.get(v) if v is not None else F.get('F%d'%kal.index(b))
        if t:
            t=re.sub(r'[ ]?⟦c\d+⟧[ ]?',lambda m:' ' if ' ' in m.group(0) else '',t); t=re.sub(r'\s+',' ',t).strip()
            if not b.rstrip().endswith((':','.',';',',')): t=t.rstrip(' :.;,') if not t.endswith('...') else t
            t=re.sub(r'^\* ?','',t) if not b.startswith('*') else t
            if t[:1]=='&' and b[:1]!='&': t=t[1:].strip()
            if sarim(t) and b[:1] not in '([{': t=re.sub(r'[)\]}]([.!?]*)$',r'\1',t[1:]) if b.rstrip()[-1:] in '.!?' else re.sub(r'[)\]}][.]*$','',t[1:]).rstrip('.')
        R[b]=t
    return R
def ar_dizi(s): return ''.join(AR.findall(s))
_G={}
def _kur(b): pg,ek=kitap_kur(b,_G['T'],_G['M']); return b,kitap_uydur(b,_G['S'][b],pg,ek),ek
def main():
    kontrol='--kontrol' in sys.argv; T,M=yukle(); B=basliklar(T); S=sayfalar(); K=kitaplar(); eks=0; hata=0; yazi=[]; sira=[]
    ek_b=[b for b,t in B.items() if not t]; print('çevrilmemiş başlık',len(ek_b))
    yk=[]; hepsi=[]
    from multiprocessing import Pool
    _G.update(T=T,M=M,S=S)
    with Pool(4) as p: KUR={b:(pg,ek) for b,pg,ek in p.map(_kur,[k['kod'] for k in K],1)}
    for k in K:
        b=k['kod']; pg,ek=KUR[b]; ad=B['KİTAP:'+k['ad']] or k['ad']
        if ek: print(k['ad'],'eksik sayfa',len(ek),'/',k['sayfa_sayisi'])
        eks+=len(ek); kay=[]
        for p in S[b]:
            t=pg.get(p['sayfa'],'')
            if p['sayfa'] not in ek:
                if bool(p['metin'].strip())!=bool(t.strip()): print('BOŞLUK FARKI',b,p['sayfa']); hata+=1
                if ar_dizi(p['metin'])!=ar_dizi(t):
                    if sorted(ar_dizi(p['metin']))!=sorted(ar_dizi(t)): print('ARAPÇA FARKI',b,p['sayfa']); hata+=1
                    else: sira.append('%s %d'%(b,p['sayfa']))
                if re.search(r'[⟦⟧]|@@|\[Meali',t): print('İŞARET KALINTISI',b,p['sayfa']); hata+=1
            y=lambda s:' > '.join((B.get(x) or x) for x in s.split(' > ')) if s else s
            r=dict(p); r['kitap']=ad; r['bolum']=y(p['bolum']); r['bu_sayfada_baslayan']=[B.get(x) or x for x in p['bu_sayfada_baslayan']]; r['metin']=t; kay.append(r)
        fh=json.load(open(KOK+'/'+k['klasor']+'/fihrist.json'))
        for r in fh: r['yol']=' > '.join((B.get(x) or x) for x in r['yol'].split(' > ')); r['baslik']=B.get(r['baslik']) or r['baslik']
        kk=dict(k); kk['ad']=ad; kk['klasor']='endonezyaca/'+k['klasor']; yk.append(kk); hepsi+=kay; yazi.append((k,ad,kay,fh))
    print('toplam eksik sayfa',eks,'hata',hata); print('söz dizimi gereği Arapça sırası değişen sayfalar:',', '.join(sira))
    if kontrol: return
    assert not eks and not hata and not ek_b
    for k,ad,kay,fh in yazi:
        d=HEDEF+'/'+k['klasor']; os.makedirs(d+'/sayfalar',exist_ok=True); md=['# '+ad,'']
        for r in kay:
            bas='Buku: %s\nHalaman: %d\n'%(ad,r['sayfa'])
            if r['bolum']: bas+='Bagian: %s\n'%r['bolum']
            if r['bu_sayfada_baslayan']: bas+='Dimulai di halaman ini: %s\n'%' | '.join(r['bu_sayfada_baslayan'])
            open(d+'/sayfalar/%04d.txt'%r['sayfa'],'w').write(bas+'Sumber: %s\n'%r['kaynak']+'-'*40+'\n'+r['metin']+'\n')
            md+=['## Halaman %d'%r['sayfa']]+(['*%s*'%r['bolum']] if r['bolum'] else [])+['',r['metin'],'']
        open(d+'/%s.jsonl'%k['kod'],'w').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in kay))
        open(d+'/%s_tam.md'%k['kod'],'w').write('\n'.join(md)); json.dump(fh,open(d+'/fihrist.json','w'),ensure_ascii=False,indent=1)
    json.dump(yk,open(HEDEF+'/kitaplar.json','w'),ensure_ascii=False,indent=1)
    open(HEDEF+'/tum_sayfalar.jsonl','w').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in hepsi)); print('yazıldı',len(hepsi))
if __name__=='__main__': main()
