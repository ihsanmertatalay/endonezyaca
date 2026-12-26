"""Terim birliği: Türkçe şartı sağlanan birimlerde mekanik değişiklik. terim_uygula.py [--yaz] ; örnek ve sayı basar."""
from parca import *
from denetle import oku
from denetlenen import bitenler
import glob
from collections import defaultdict
B=lambda *x:set(x)
MAHK=B(11246,11606,11626,16166,18406,19164,19577,24834,25422,28167)
# (Türkçe şartı | None, Türkçe dışlama | None, birim kümesi | None, aranan, yeni)
K=[
 (None,None,None,r'\b([Ii])lmulyakin',r'\1lmul yaqin'),(None,None,None,r'\b([Aa])inulyakin',r'\1inul yaqin'),
 (None,None,None,r'\b([Hh])a(?:kul|qqul)ya[kq]in',r'\1aqqul yaqin'),(None,None,None,r'\b([Hh])aqqulyaqin',r'\1aqqul yaqin'),
 (None,None,None,r'\b([Kk])arinah',lambda m:'Qarinah' if m[1]=='K' else 'qarinah'),
 (None,None,None,r'\b[Ee]ra Kebebasan','masa Kebebasan'),
 (None,None,None,r"\b([Ii])jma\b(?!['’])",r'\1jmak'),
 (r'mahkeme-i k[üu]br',None,None,r'pengadilan akbar','pengadilan agung'),
 (None,None,None,r'\b([Rr])isih\b',r'\1isi'),
 (None,None,None,r'adat-istiadat','adat istiadat'),
 (r'garaz|ağraz',None,None,r'\bbermaksud (?:buruk|jahat)','berniat jahat'),
 (r'garaz|ağraz',None,None,r'\b([Mm])aksud-maksud (?:buruk|jahat)',lambda m:('N' if m[1]=='M' else 'n')+'iat-niat jahat'),
 (r'garaz|ağraz',None,None,r'\b([Mm])aksud (?:buruk|jahat)',lambda m:('N' if m[1]=='M' else 'n')+'iat jahat'),
 (r'dava|müdde|iddia',r'iddianame|makam-ı iddia|ittihamname|iddiac',None,r'\bdakwaan-dakwaan',r'pernyataan-pernyataan'),
 (r'dava|müdde|iddia',r'iddianame|makam-ı iddia|ittihamname|iddiac',None,r'\b([Dd])akwaan',lambda m:('P' if m[1]=='D' else 'p')+'ernyataan'),
 (r'şuunat|şuûnat',None,B(495,9252,9861,10227,19776),r'\bperihal',"syu'un"),
 (r'k[ıi]yye',None,None,r'\bk[iı]yye','okka'),
 (r'Arkadaş',None,None,r'\bSahabat!','Wahai kawan!'),
 (r'Kahhar-ı Zülcelal',None,B(4507),r'Maha Perkasa lagi Maha Agung','Maha Menundukkan lagi Maha Agung'),
 (r'Kahhar-ı Zülcelal',None,B(10861,18870),r'keperkasaan Zat Yang Maha Perkasa lagi Maha Agung','kemurkaan Zat Yang Maha Menundukkan lagi Maha Agung'),
 (r'Meşîhat|Meşihat',None,None,r'\b[Kk]antor Masyikhah(?: Islamiyah)?','kantor Syekhul Islam'),
 (r'Meşîhat|Meşihat',None,None,r'\bMasyikhah Islamiyah','jawatan Syekhul Islam'),
 (r'Meşîhat|Meşihat',None,None,r'\bMasyikhah','kantor Syekhul Islam'),
 (r'divan-ı riyaset',None,None,r'dewan pimpinan','dewan kepresidenan'),
 (r'lümme-i şeyt',None,None,r'\blammah syaithaniyah','titik bisikan setan'),
 (r'beş para|on para',None,None,r'\b(lima|sepuluh) sen\b',r'\1 para'),
 (r'fezleke',None,None,r'\b([Ss])impulan ringkas',lambda m:('I' if m[1]=='S' else 'i')+'khtisar'),
 (r'suç mevzuu',None,None,r'pokok kejahatan','pokok tindak pidana'),
 (None,None,B(10855),r'berjiwa jujur','berhati nurani'),
]
def main():
    ix={u['id']:u for u in U}; bit=bitenler(); say=defaultdict(int); orn=defaultdict(list); yaz='--yaz' in sys.argv
    for f in sorted(glob.glob(P+'/*.id.txt')):
        ad=os.path.basename(f)[:-7]
        if ad not in bit: continue
        s=open(f,encoding='utf-8').read(); par=re.split(r'(?m)^(@@\w+)$',s); d=0
        for j in range(1,len(par),2):
            k=par[j][2:]; tr=ix[int(k)]['metin'] if k.isdigit() else ''
            for n,(sart,dis,kume,a,y) in enumerate(K):
                if sart and not re.search(sart,tr,re.I): continue
                if dis and re.search(dis,tr,re.I): continue
                if kume is not None and (not k.isdigit() or int(k) not in kume): continue
                if n in(13,14) and int(k) in MAHK: continue
                t=par[j+1]; m0=re.search(a,t)
                if not m0: continue
                t2,c=re.subn(a,y,t); say[n]+=c; d+=c; par[j+1]=t2
                if len(orn[n])<3: orn[n].append((k,t[max(0,m0.start()-45):m0.end()+40].replace('\n','⏎')))
        if yaz and d: open(f,'w',encoding='utf-8').write(''.join(par))
    for n in range(len(K)): print(n,K[n][3],say[n],orn[n])
if __name__=='__main__': main()
