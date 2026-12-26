"""Fihrist başlıkları: metindeki birimle eşleşen başlık onun çevirisini alır, kalanlar 90_fihrist_001 parçasında çevrilir."""
from ortak import *
def esle():
    U=json.load(open(CAL+'/birimler.json')); ix={};ixn={}
    for u in U:
        if not u['ar']:
            ix.setdefault(u['metin'].strip(),u['id']); ixn.setdefault((norm2(u['metin']),u['metin'].isupper()),u['id'])
    seen=collections.OrderedDict()
    for k in kitaplar(): seen.setdefault('KİTAP:'+k['ad'],None)
    for k in kitaplar():
        for r in json.load(open(KOK+'/'+k['klasor']+'/fihrist.json')):
            b=r['baslik']
            if b not in seen: seen[b]=ix.get(b,ixn.get((norm2(b),b.isupper())))
    return seen
if __name__=='__main__':
    s=esle(); kal=[b for b,v in s.items() if v is None]
    json.dump(kal,open(CAL+'/basliklar.json','w'),ensure_ascii=False,indent=0)
    o=['# PARÇA 90_fihrist_001 — kitap adları ve fihrist başlıkları. Her birim bağımsız bir başlıktır; bir satırda kalır.',
       '# "@" işaretinden sonrası, başlığın metindeki yerini gösteren çapadır (ilk kelimeler ya da #sayfa): @ ve #sayı aynen kalır, @ sonrası kelimeler de çevrilir.',
       '# Metin içindeki aynı başlığın çevirisiyle aynı ifade kullanılmalı (grep ile parcalar/*.tr.txt ve *.id.txt içinde bakılabilir).']
    for i,b in enumerate(kal):
        if b.startswith('KİTAP:'): o+=['# (kitap adı — kılavuzun 5. bölümündeki karşılık)','@@F%d'%i,b[6:]]
        else: o+=['@@F%d'%i,b]
    open(CAL+'/parcalar/90_fihrist_001.tr.txt','w').write('\n'.join(o)+'\n'); print(len(kal))
