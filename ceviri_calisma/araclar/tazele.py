"""Uyarlanan birimlerin dayandığı çeviri sonradan düzeltildiyse, düzeltmeyi uyarlanmış kopyaya taşır.
tazele.py [--yaz] ; taşınamayanlar listelenir (tazele_kalan.json)."""
from parca import *
from birlestir import yukle
from denetle import oku
from difflib import SequenceMatcher
import glob
def duz(t):
    t=re.sub(r'[ ]?⟦c\d+⟧[ ]?',lambda m:' ' if ' ' in m.group(0) else '',t); return t.strip()
def yeni_taslak(u,T):
    rt=[];txt=[];say=0
    for x in u['refs']:
        for w,_ in toks(U[x]['metin']): rt.append(w)
        txt.append(re.sub(r'⟦A(\d+)⟧',lambda m,s=say:'⟦R%d⟧'%(int(m.group(1))+s),T[x])); say+=len(U[x]['ar'])
    qt=[w for w,_ in toks(u['metin'])]; ra=[i for i,w in enumerate(rt) if w=='§']; qa=[i for i,w in enumerate(qt) if w=='§']; mp={}
    for op,a,a2,b1,b2 in SequenceMatcher(None,rt,qt,autojunk=False).get_opcodes():
        if op=='equal':
            for t in range(a2-a):
                if rt[a+t]=='§': mp[ra.index(a+t)+1]=qa.index(b1+t)+1
    d=duz('\n'.join(txt)); return re.sub(r'⟦R(\d+)⟧',lambda m:'⟦A%s⟧'%mp.get(int(m.group(1)),'?'),d)
W=re.compile(r'⟦[^⟧]*⟧|\w+|[^\w\s]|\n|[ \t]+')
def tasi(eski,yeni,id_):
    """eski→yeni taslak farklarını id_ metnine uygular -> (metin, taşınamayan farklar)"""
    a,b=W.findall(eski),W.findall(yeni); c=W.findall(id_); kal=[]
    # id_ içindeki hizalama (⟦cN⟧ atlanır)
    ci=[i for i,w in enumerate(c) if not re.match(r'⟦c\d+⟧',w)]; cc=[c[i] for i in ci]
    es={}
    for m in SequenceMatcher(None,a,cc,autojunk=False).get_matching_blocks():
        for k in range(m.size): es[m.a+k]=m.b+k
    deg=[]
    for op,i,i2,j,j2 in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': continue
        if all(k in es for k in range(i,i2)) and (i==i2 or es[i2-1]-es[i]==i2-1-i) and (i==0 or i-1 in es) and (i2==len(a) or i2 in es):
            s=es[i] if i<i2 else (es[i-1]+1 if i else 0); e=s+(i2-i)
            if (i and s!=es[i-1]+1) or (i2<len(a) and e!=es[i2]): kal.append((''.join(a[max(0,i-6):i2+6]),''.join(b[max(0,j-6):j2+6]))); continue
            deg.append((s,e,b[j:j2]))
        elif ''.join(b[j:j2]).strip() and ''.join(b[j:j2]) in id_ and i2-i<4: pass
        else: kal.append((''.join(a[max(0,i-6):i2+6]),''.join(b[max(0,j-6):j2+6])))
    for s,e,y in reversed(deg):
        cs=ci[s] if s<len(ci) else len(c); ce=ci[e-1]+1 if e>s else cs
        isr=[w for w in c[cs:ce] if re.match(r'⟦c\d+⟧',w)]; c[cs:ce]=isr+y
    return ''.join(c),kal,len(deg)
def main():
    T,M=yukle(); ix={u['id']:u for u in U}; tk=0;tb=0;K=[]
    from denetlenen import bitenler; bit=bitenler()
    for f in sorted(glob.glob(P+'/*_u[0-9][0-9].taslak.txt')):
        if os.path.basename(f)[:-11] not in bit: continue
        idf=f.replace('.taslak.','.id.'); 
        if not os.path.exists(idf): continue
        E,_=oku(f); I,_=oku(idf); s=open(idf,encoding='utf-8').read(); t0=open(f,encoding='utf-8').read(); s1=s;t1=t0
        for k,e in E.items():
            y=yeni_taslak(ix[int(k)],T)
            if y==e.strip() or k not in I: continue
            m,kal,n=tasi(e.strip(),y,I[k]); tb+=1; tk+=n
            if m!=I[k]: s1=s1.replace('@@%s\n%s'%(k,I[k]),'@@%s\n%s'%(k,m)); 
            t1=t1.replace('@@%s\n%s'%(k,e),'@@%s\n%s'%(k,y))
            for a,b in kal: K.append({'parca':os.path.basename(idf)[:-7],'birim':int(k),'eski':a,'yeni':b})
        if '--yaz' in sys.argv and (s1!=s or t1!=t0): open(idf,'w',encoding='utf-8').write(s1); open(f,'w',encoding='utf-8').write(t1)
    print('kaynağı değişen birim',tb,'taşınan fark',tk,'taşınamayan',len(K)); json.dump(K,open(CAL+'/tazele_kalan.json','w'),ensure_ascii=False,indent=0)
    return K
if __name__=='__main__':
    for x in main()[:25]: print(x)
