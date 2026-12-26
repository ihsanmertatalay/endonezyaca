"""Bir parçanın çevirisini denetler: python3 denetle.py <parça_adı> [...]. HATA varsa düzeltilmeden bitmiş sayılmaz."""
import re,sys,os
P=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'parcalar')
AR=re.compile('[\u0621-\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufeff]+')
def oku(f,kaynak=False):
    d={};k=None;sira=[]
    for l in open(f,encoding='utf-8').read().split('\n'):
        m=re.match(r'^@@([MF]?\d+)\s*$',l)
        if m: k=m.group(1); d[k]=[]; sira.append(k); continue
        if l.startswith('# ') and (kaynak or k is None or l.startswith('# ---') or l.startswith('# PARÇA')):
            if kaynak: k=None if l.startswith('# ---') else k
            continue
        if k is not None: d[k].append(l)
    return {k:'\n'.join(v).strip() for k,v in d.items()},sira
def cumle(s): # ⟦An: …⟧ -> ⟦An⟧
    return re.sub(r'⟦A(\d+): .*?⟧',r'⟦A\1⟧',s,flags=re.S)
def parcala(s):
    r=[[]]
    for m in re.finditer(r'⟦(A|c)(\d+)⟧',s):
        if m.group(1)=='c': r.append(['c'+m.group(2)])
        else: r[-1].append('A'+m.group(2))
    return [([x[0]] if x and x[0][0]=='c' else [])+sorted(y for y in x if y[0]=='A') for x in r]
def denetle(nm):
    H=[];W=[]
    S,ss=oku(P+'/'+nm+'.tr.txt',True); f=P+'/'+nm+'.id.txt'
    if not os.path.exists(f): return ['çeviri dosyası yok: '+f],[]
    T,ts=oku(f)
    if len(ts)!=len(set(ts)): H.append('yinelenen birim: '+str([x for x in set(ts) if ts.count(x)>1]))
    for k in ss:
        if k not in T or not T[k]: H.append('@@%s eksik/boş'%k)
    for k in ts:
        if k not in S: H.append('@@%s kaynakta yok'%k)
    for k in ss:
        if not T.get(k): continue
        s,t=S[k],T[k]
        if k[0]=='M':
            if AR.findall(s)!=AR.findall(t): H.append('@@%s: meal içindeki Arapça aynen korunmalı'%k)
        else:
            s=cumle(s)
            if re.search(r'⟦A\d+:',t): H.append('@@%s: yalnız ⟦An⟧ yazılmalı, içi yazılmamalı'%k); continue
            a,b=parcala(s),parcala(t)
            if a!=b: H.append('@@%s: ⟦⟧ işaretleri uyuşmuyor. kaynak=%s çeviri=%s'%(k,a,b))
            if AR.search(t): H.append('@@%s: çeviride Arap harfli metin var: %s'%(k,AR.search(t).group(0)))
        for ch in '{}[]':
            if s.count(ch)!=t.count(ch): H.append('@@%s: "%s" sayısı kaynak %d, çeviri %d'%(k,ch,s.count(ch),t.count(ch)))
        ns=sorted(re.findall(r'\d+',re.sub(r'⟦.*?⟧','',s))); nt=sorted(re.findall(r'\d+',re.sub(r'⟦.*?⟧','',t)))
        if ns!=nt: W.append('@@%s: rakamlar farklı: kaynak %s | çeviri %s'%(k,[x for x in ns if ns.count(x)>nt.count(x)],[x for x in nt if nt.count(x)>ns.count(x)]))
        ls,lt=len(re.sub(r'⟦.*?⟧','',s)),len(re.sub(r'⟦.*?⟧','',t))
        if ls>200 and not .8<lt/ls<1.9: W.append('@@%s: uzunluk oranı %.2f (eksik/fazla olabilir)'%(k,lt/ls))
        if s.count('\n')!=t.count('\n') : W.append('@@%s: satır sayısı kaynak %d, çeviri %d'%(k,s.count('\n')+1,t.count('\n')+1))
        for w in re.findall(r"\b(?:ve|bir|ile|olan|için|değil|gibi|Hazret-i|Cenab-ı|Risale-i|Üstad)\b",t): W.append('@@%s: Türkçe kalıntı: %s'%(k,w))
        if re.search(r'\((?:yakni|yaitu|maksudnya|artinya|baca)\b',t) and '(' not in s: W.append('@@%s: eklenmiş açıklama olabilir'%k)
        if re.search(r'^#',t,re.M): H.append('@@%s: çeviride # satırı var'%k)
    return H,W
if __name__=='__main__':
    kod=0
    for nm in sys.argv[1:]:
        H,W=denetle(nm)
        for h in H: print('HATA ',nm,h)
        for w in W: print('UYARI',nm,w)
        print(nm,'TAMAM' if not H else 'HATALI (%d)'%len(H),'| uyarı:',len(W)); kod|=bool(H)
    sys.exit(kod)
