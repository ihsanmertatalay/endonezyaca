"""Kusur türlerine göre (ettirgen, belki, ancak, soru, gereklilik…) ikinci bir göz gereken yerleri seçip hedef/NN.txt dosyalarına böler."""
import re,json,collections,os,sys
from birlestir import U,yukle,CAL
T,M=yukle(); S=collections.OrderedDict()
def ekle(ad,i,pos): S.setdefault(i,[]).append((ad,pos))
def f(ad,tr,idr=None,yok=None):
    for u in U:
        m=u['metin']; t=T[u['id']]; h=list(re.finditer(tr,m))
        if h and (idr is None or re.search(idr,t)) and (yok is None or not re.search(yok,t)):
            for x in h: ekle(ad,u['id'],x.start())
f('BELKİ',r'\b[Bb]elki\b',r'\b[Ss]ebaliknya\b')
f('BELKİ',r'\bbelki\b',None,r'melainkan|tetapi|bahkan|Bahkan|justru|[Ss]ebaliknya|mungkin|barangkali')
f('ANCAK',r'\bancak\b',None,r'[Hh]anya|cuma|kecuali|tetapi|namun|semata|baru')
f('GÜYA',r'(?i)\bgüya\b',None,r'(?i)seakan|seolah|konon|laksana|bagaikan')
f('SORU EKSİK',r'\?',None,r'\?')
f('YA…YA',r'\b[Yy]a\b[^.]{3,200}\b(?:veyahut|veya|ya da|yahut|ya)\b',None,r'\b(atau|ataupun|baik)\b')
f('ÇİFT OLUMSUZ',r'\b(?:\w+(?:maz|mez|mıyor|miyor|madı|medi|mamış|memiş)\w*)\s+(?:değil|olmaz|olmasın|değildir)\b')
f('GEREKLİLİK',r'(?i)\b(?:muhal|mümteni|mümkin|vâcib|zarurî)\w*',None,r'(?i)mustahil|mumkin|mungkin|wajib|niscaya|mumtani|harus|perlu|darurat|keniscayaan|badihi|mesti|tak terelakkan|tidak boleh tidak|muhal')
f('NEREDE KALDI',r'(?i)nerede kald|kaldı ki|nerde kald')
f('HİÇ OLMAZSA',r'(?i)hiç olmazsa',None,r'(?i)setidak|paling tidak|sekurang|minimal')
f('RAĞMEN',r'(?i)rağmen|halde\b',None,r'(?i)meski|walau|padahal|sekalipun|biarpun|kendati|sedangkan|namun|tetapi|dalam keadaan|ketika|sementara|saat|jika|maka|apabila|bila|selain|sambil|seraya|sebagai|karena|dengan|tanpa|akan')
f('GARAZ',r'(?i)\bgaraz',None,r'niat jahat|motif|kepentingan|niat buruk|pamrih|bermaksud|tendensi')
f('DAVA',r"(?i)\b(?:dava|da'va)\w*",r'\b(?:seruan|gugatan|tuntutan)\b')
f('ETTİRGEN',r'(?i)\b\w*(?:dedirt|dedir\w*t|söylett|söyletm|söyletir|söyletiy|konuşturm|konuşturu|konuşturd|okuttur|okutt|okutuy|okuturl|yazdır|ağlatt|ağlatı|güldürü|sevdir|sustur|unuttur|düşündür|inandır|(?:imza|kabul|tasdik|itiraf|ikrar|ilân|ihsas|zikr|tesbih|secde|iman|tahakkuk|icra|icad|ifa|terk|zann|aff|hiss|idrak|istihdam|telakki|tasavvur|ihtar|teslim|mağlub|mecbur|tebdil|teşhir|tatbik|tasvib|teşhis|takdir|tahsin|temaşa|seyr|gark|kesb) ?ettir)\w*')
for u in U:
    if '?' not in u['metin'] and '?' in T[u['id']]: ekle('SORU FAZLA',u['id'],int(T[u['id']].index('?')/len(T[u['id']])*len(u['metin'])))
def kes(s,p,w):
    if len(s)<=2*w+200: return s
    a=max(0,p-w); b=min(len(s),p+w)
    while a>0 and s[a-1] not in '.!?\n' and p-a<w+400: a-=1
    while b<len(s) and s[b-1] not in '.!?\n' and b-p<w+400: b+=1
    return ('… ' if a else '')+s[a:b]+(' …' if b<len(s) else '')
X=[]
for i in sorted(S):
    m=U[i]['metin']; t=T[i]; tr=lambda L:', '.join(sorted({a for a,_ in L}))
    if len(m)<=1300: X.append('@@%d [%s]\nTR: %s\nID: %s\n'%(i,tr(S[i]),m,t)); continue
    L=sorted(S[i],key=lambda x:x[1]); k=0
    while k<len(L):
        p=L[k][1]; b=[x for x in L[k:] if x[1]-p<500]; k+=len(b); o=(p+b[-1][1])//2; w=350+(b[-1][1]-p)//2
        X.append('@@%d [%s] (uzun birimden kesit)\nTR: %s\nID: %s\n'%(i,tr(b),kes(m,o,w),kes(t,int(o/len(m)*len(t)),w*2)))
G=int(sys.argv[1]); tot=sum(map(len,X)); os.makedirs(CAL+'/hedef',exist_ok=True); g=[]; c=0; k=1; print(len(X),'kayıt',len(S),'birim',tot,collections.Counter(a for L in S.values() for a,_ in L))
for x in X:
    g.append(x); c+=len(x)
    if c>tot/G and k<G: open(CAL+'/hedef/%02d.txt'%k,'w').write('\n'.join(g)); print(k,len(g),c,end=' ; '); g=[]; c=0; k+=1
open(CAL+'/hedef/%02d.txt'%k,'w').write('\n'.join(g)); print(k,len(g),c)
