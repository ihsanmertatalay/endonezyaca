"""Bütün çevirilere uygulanan kesin yazım/terim düzeltmeleri (mekanik). Yalnız ajan çalışmazken çalıştırılır."""
import glob,re,os,sys,collections
P=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'parcalar')
K=[(r'Ahmadiyah','Ahmad'),(r'Koleksiyon','Koleksi'),(r'koleksiyon','koleksi'),(r'\bkejeniusan','kegeniusan'),(r'\bKejeniusan','Kegeniusan'),
   (r'\bjenius','genius'),(r'\bJenius','Genius'),(r'([Pp])ohon Tuba\b',r'\1ohon Thuba'),(r'menjajakan diri','menonjolkan diri'),
   (r'\bSAW(⟦c\d+⟧)? SAW\b',r'SAW\1'),(r'[“”]','"'),(r'\bmentari azali','Mentari Azali'),(r'Sultan azali dan abadi','Sultan Azali dan Abadi')]
if __name__=='__main__':
    c=collections.Counter()
    for f in glob.glob(P+'/*.id.txt'):
        s=t=open(f,encoding='utf-8').read()
        for a,b in K:
            t,n=re.subn(a,b,t); c[a]+=n
        if t!=s and '--yaz' in sys.argv: open(f,'w',encoding='utf-8').write(t)
    print(c)
