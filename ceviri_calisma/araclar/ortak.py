"""Ortak ayrıştırma: sayfa -> satır -> parça (metin / Arapça ibare / meal) -> blok (birleşik paragraf)."""
import json,re,os,collections
KOK=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAL=os.path.join(KOK,'ceviri_calisma')
ARC='\u0600-\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufeff\ufe5b\ufe5c'
AR=re.compile('['+ARC+']')
LAT=re.compile(r'[A-Za-zÀ-ɏ]')
ARUN=re.compile(r'[~|\u202a\u202c]*['+ARC+r'](?:[^A-Za-zÀ-ɏ\n\[\]{}]*['+ARC+r'|])*')
SEP=re.compile(r'^\s*\*(\s*\*)*\s*$|^[\s.…\-:%]+$')

def meal_end(s,i):
    d=0
    for k in range(i,len(s)):
        if s[k]=='[': d+=1
        elif s[k]==']':
            d-=1
            if d==0: return k+1
    return len(s)

def segs(line):
    """-> list of ('t',text) | ('a',arapca,meal|None)"""
    out=[];i=0
    m0=line.find('[Meali:')
    pre=line if m0<0 else line[:m0]
    if AR.search(pre) and not LAT.search(pre):
        ar=pre.rstrip()
        if m0<0: return [('a',ar,None)]
        e=meal_end(line,m0)
        out.append(('a',ar,line[m0+7:e-1].strip() if line[e-1]==']' else line[m0+7:].strip())); i=e
    while i<len(line):
        m=ARUN.search(line,i)
        if not m:
            out.append(('t',line[i:])); break
        # '{' '[' içindeki Arapça da yakalanır
        if m.start()>i: out.append(('t',line[i:m.start()]))
        e=m.end(); mm=re.match(r'\s*\[Meali:',line[e:])
        if mm:
            st=e+mm.end()-7; en=meal_end(line,st)
            out.append(('a',m.group(0),line[st+7:en-1].strip())); i=en
        else:
            out.append(('a',m.group(0),None)); i=e
    return [s for s in out if not(s[0]=='t' and s[1]=='')]

TR=str.maketrans({'â':'a','î':'i','û':'u','Â':'a','Î':'i','Û':'u','İ':'i','I':'i','ı':'i','ö':'o','Ö':'o','ü':'u','Ü':'u','ş':'s','Ş':'s','ç':'c','Ç':'c','ğ':'g','Ğ':'g','ۛ':'g'})
TOK=re.compile(r"⟦A(\d+)⟧|[^\W_]+(?:['’‘`´\-]+[^\W_]+)*")
def norm(w): return re.sub(r"['’‘`´\-]",'',w).translate(TR).lower()

class Blok:
    __slots__=('kitap','satirlar','ar','sayfalar','metin','toks','sep','bas')
    # metin: placeholder'lı metin (satırlar \n ile); ar: [(arapca,meal)]
    # sayfalar: [(karakter_konumu, sayfa_no)] bu blokta BAŞLAYAN sayfalar (konum 0 => blok sayfa başında)
def kitaplar(): return json.load(open(KOK+'/kitaplar.json'))
def sayfalar():
    d=collections.OrderedDict()
    for l in open(KOK+'/tum_sayfalar.jsonl'):
        r=json.loads(l); d.setdefault(r['kitap_kodu'],[]).append(r)
    return d

def bloklar(ps,basliklar):
    """bir kitabın sayfalarından blok listesi. Her blok dict: metin, ar, sayfa=[(pos,sayfa)], sep"""
    out=[];cur=None
    baslik={norm2(b) for b in basliklar}
    prev_raw=None; prev_kind=None
    for p in ps:
        newpage=p['sayfa']
        lines=[l.strip() for l in p['metin'].split('\n') if l.strip()]
        if not lines:
            out.append({'metin':'','ar':[],'sayfa':[(0,newpage)],'sep':True}); cur=None; prev_raw=None; continue
        for li,l in enumerate(lines):
            if SEP.match(l):
                out.append({'metin':l,'ar':[],'sayfa':[(0,newpage)] if li==0 else [],'sep':True}); cur=None; prev_raw=None; continue
            sg=segs(l)
            arline= all(s[0]=='a' for s in sg)
            join=None
            if cur is not None and prev_raw is not None:
                first=l[0]
                a_open = prev_kind=='t' and prev_raw[-1] not in '.!?:"”)]}…\'’*;@' and norm2(prev_raw) not in baslik
                longp = len(prev_raw)>70 or (prev_raw[0].islower() and len(prev_raw)>20)
                low = first.islower() or first in ',.;)]}!?…' or (first in '"' and len(l)>1 and l[1].islower() and prev_raw[-1] not in '.!?:')
                if li==0:   # sayfa geçişi
                    if low and not(l[:3] in('a) ','b) ')): join=' ' if (prev_kind=='t' and not arline) else '\n'
                    elif a_open and longp: join='\n' if arline else ' '
                    elif prev_kind=='t' and prev_raw[-1] in ';,' : join='\n' if arline else ' '
                    elif arline and prev_kind=='a' and not l.count('[Meali') and prev_raw.count('[Meali')==0 and prev_raw[-1] not in '.': join=' '
                else:
                    if low: join='\n'
                    elif arline and prev_kind=='t' and (a_open or prev_raw[-1] in ',;') and (len(prev_raw)>25 or prev_raw[0].islower() or prev_raw in('ve','Hem','Evet','İşte','Sonra','Şu','Bu')): join='\n'
                    elif arline and prev_kind=='t' and prev_raw in('Hem','Evet','İşte','Sonra','Şu','Bu','Ve','Demek','Yani'): join='\n'
            if join is None:
                cur={'metin':'','ar':[],'sayfa':[],'sep':False}; out.append(cur)
            t=''
            for s in sg:
                if s[0]=='t': t+=s[1]
                else:
                    cur['ar'].append((s[1],s[2])); t+='⟦A%d⟧'%len(cur['ar'])
            if join: cur['metin']+=join
            if li==0: cur['sayfa'].append((len(cur['metin']),newpage))
            cur['metin']+=t
            prev_raw=l; prev_kind='a' if sg[-1][0]=='a' else 't'
            if arline: prev_kind='a'
    return out
def norm2(s): return ' '.join(norm(m.group(0)) for m in TOK.finditer(s))
def toks(metin):
    r=[]
    for m in TOK.finditer(metin):
        if m.group(1): r.append(('§',m.start()))
        else: r.append((norm(m.group(0)),m.start()))
    return r
