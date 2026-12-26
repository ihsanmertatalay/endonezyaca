"""Küçük farklı tekrarlar: mevcut çeviriyi taslak olarak .id.txt'ye koyar. uyarla.py <kitap...> ; kaynak çevirisi hazır olmayanı atlar."""
from parca import *
from birlestir import yukle
from difflib import SequenceMatcher
def main():
    T,M=yukle(); H=set()
    from denetlenen import bitenler
    from denetle import oku
    for a in bitenler():
        if os.path.exists(P+'/'+a+'.id.txt'): H|={int(k) for k in oku(P+'/'+a+'.id.txt')[0] if k.isdigit()}
    NO={k['kod']:'%02d'%k['sira'] for k in kitaplar()}; r=[]
    import glob
    VAR={int(m) for f in glob.glob(P+'/*_u[0-9][0-9].tr.txt') for m in re.findall(r'^@@(\d+)$',open(f).read(),re.M)}
    kar=None; ks=sys.argv[1:]
    if ks[0]=='--karma': kar=ks[1]; ks=[ks[2:]]
    for b in ks:
        L=[u for u in U if (u['kitap'] in b if kar else u['kitap']==b) and not yeni_mi(u) and u['id'] not in T and u['id'] not in VAR]
        haz=[u for u in L if all(x in T and x in H for x in u['refs'])]
        if len(haz)<len(L): print(b,'kaynağı hazır olmayan',len(L)-len(haz),file=sys.stderr)
        ch=[];cur=[];sz=0
        for u in haz:
            if cur and sz+boy(u)>24000: ch.append(cur);cur=[];sz=0
            cur.append(u); sz+=boy(u)
        if cur: ch.append(cur)
        on=kar or NO[b]+'_'+b; n0=len([f for f in os.listdir(P) if re.match(on+r'_u\d+\.tr',f)])
        for n,c in enumerate(ch,n0+1):
            nm='%s_u%02d'%(on,n); r.append(nm)
            out=['# PARÇA %s — uyarlama (küçük farklı tekrarlar)'%nm,'# --- BİRİMLER ---']; dr=[]
            for u in c:
                rt=[];rp=[];txt=[];say=0
                for x in u['refs']:
                    ru=U[x]
                    for w,_ in toks(ru['metin']): rt.append(w)
                    txt.append(re.sub(r'⟦A(\d+)⟧',lambda m,s=say:'⟦R%d⟧'%(int(m.group(1))+s),T[x])); say+=len(ru['ar'])
                q=toks(u['metin']); qt=[w for w,_ in q]
                sm=SequenceMatcher(None,rt,qt,autojunk=False); mp={}
                ra=[i for i,w in enumerate(rt) if w=='§']; qa=[i for i,w in enumerate(qt) if w=='§']; f=[]
                for op,a,a2,b1,b2 in sm.get_opcodes():
                    if op=='equal':
                        for t in range(a2-a):
                            if rt[a+t]=='§': mp[ra.index(a+t)+1]=qa.index(b1+t)+1
                    else: f.append('"%s" → "%s"'%(' '.join(rt[a:a2])[:400],' '.join(qt[b1:b2])[:400]))
                d='\n'.join(txt); d=re.sub(r'[ ]?⟦c\d+⟧[ ]?',lambda m:' ' if ' ' in m.group(0) else '',d)
                d=re.sub(r'⟦R(\d+)⟧',lambda m:'⟦A%s⟧'%mp.get(int(m.group(1)),'?'),d)
                out.append('# FARK (önceki metin → bu metin): '+' ; '.join(f)); out.append('@@%d'%u['id']); out.append(goster(u))
                dr+=['@@%d'%u['id'],d.strip()]
            open(P+'/'+nm+'.tr.txt','w').write('\n'.join(out)+'\n'); open(P+'/'+nm+'.taslak.txt','w').write('\n'.join(dr)+'\n')
    print(json.dumps(r))
if __name__=='__main__': main()
