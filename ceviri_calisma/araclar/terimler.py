"""Terim birliği taraması: her konu için birim + Türkçe cümle + Endonezyaca cümle listesi üretir (terim/<konu>.txt)."""
from ekyeri import *
import glob
from denetle import oku,P
KONU={
 'dakwaan':(r'\b[Dd]akwaan',None),
 'garaz':(r'maksud (?:buruk|jahat)|kedengkian',r'[Gg]araz|[Aa]ğraz|GARAZ'),
 'sefahet':(r'kemaksiatan|kefasikan|ahli maksiat|pelesiran|kebejatan',r'[Ss]ef[aâ]h|[Ss]efih|SEFAH'),
 'kiyas':(r'\b[Kk]ias\b|\b[Kk]iaskan',None),
 'mahkeme':(r'[Pp]engadilan (?:[Aa]kbar|[Bb]esar|agung)|[Mm]ahkamah (?:[Tt]erbesar|[Bb]esar|[Aa]gung|[Aa]kbar)',None),
 'ustaz':(r'\bUstaz kita\b',None),
 'hikmet':(r'ilmu (?:hikmah|kebijaksanaan)|ahli hikmah|\bfilsafat Ilahi|hikmah (?:modern|baru)',None),
 'kucuk':(r'\bKecil (?:Hüsrev|Lütf[üi]|Ali|Abdurrahman)|\b(?:Hüsrev|Lütf[üi]|Ali|Abdurrahman|Said|Mustafa|Ahmed|Sabri|Mehmed) Kecil\b|\bKüçük (?:Hüsrev|Lütf[üi]|Abdurrahman|Said)',None),
 'harareti':(r'panas (?:naluriah|bawaan)|panas alami(?! tubuh)',None),
 'velayet':(r'kewalian besar|kewalian terbesar',None),
 'mudafaa':(r'[Pp]embelaan (?:terhadap|atas)|membela (?:diri )?terhadap',None),
 'cerbeze':(r'silat lidah|kelicikan(?! berpikir)',r'[Cc]erbeze'),
 'suphe':(r'penghidupan|menghidup-hidup',None),
 'isyankar':(r'melepaskan diri dari tanggung|\bhasil bumi\b',None),
}
if __name__=='__main__':
    T,M=yukle(); ix={u['id']:u for u in U}; os.makedirs(CAL+'/terim',exist_ok=True); yer={}
    for f in glob.glob(P+'/*.id.txt'):
        for k in oku(f)[0]: yer[k]=os.path.basename(f)[:-7]
    cum=lambda t:[x.strip() for x in re.split(r'(?<=[.!?…])\s+|\n',t) if x.strip()]
    for ad,(ri,rt) in KONU.items():
        o=[];n=0
        for i,t in T.items():
            if not isinstance(i,int) or not re.search(ri,t): continue
            s=ix[i]['metin']
            if rt and not re.search(rt,s): continue
            n+=1; o.append('@@%d (%s)'%(i,yer.get(str(i),'?'))); o+=['ID: '+x for x in cum(t) if re.search(ri,x)]
            tr=cum(s)
            if rt: tr=[x for x in tr if re.search(rt,x)]
            elif len(s)>1500: 
                # çeviride bulunan cümlenin yaklaşık yerinden Türkçe kesit
                p=re.search(ri,t).start()/len(t); c=int(p*len(s)); tr=['…'+s[max(0,c-700):c+700].replace('\n',' ')+'…']
            o+=['TR: '+x for x in tr]; o.append('')
        open(CAL+'/terim/%s.txt'%ad,'w').write('\n'.join(o)); print(ad,n,len('\n'.join(o)))
