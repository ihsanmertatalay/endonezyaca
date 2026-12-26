"""Denetçi ajanların onayladığı düzeltme listelerini uygular: yama.py wf_… [wf_…] [--yaz]
Şart: 'eski' birimde birebir ve tek geçer; ⟦…⟧ işaretleri korunur. Uygulanamayanlar listelenir."""
from parca import *
from denetle import oku
import glob,json
IS=re.compile(r'⟦[^⟧]*⟧')
def main():
    Y={}
    for f in sorted(glob.glob(P+'/*.id.txt')):
        for k in oku(f)[0]: Y[k]=f
    S={}; n=0; red=[]; aynı=0
    for r in [a for a in sys.argv[1:] if a.startswith('wf_')]:
        ev=[json.loads(l) for l in open(glob.glob('/root/.claude/projects/-home-user-endonezyaca/*/subagents/workflows/%s/journal.jsonl'%r)[0])]
        et={e['agentId']:e.get('label','') for e in ev if e.get('type')=='started'}
        for e in ev:
            if e.get('type')!='result' or not et.get(e['agentId'],'').startswith('denetim') or not isinstance(e.get('result'),dict): continue
            for d in e['result']['duzeltmeler']:
                k=re.sub(r'^@@','',str(d['birim'])).strip(); a,b=d['eski'],d['yeni']
                if a==b: continue
                if k not in Y: red.append((k,'birim yok',a[:80])); continue
                f=Y[k]; s=S.get(f) or open(f,encoding='utf-8').read(); m=re.search(r'(?m)^@@%s$'%re.escape(k),s); x=re.compile(r'(?m)^@@\w+$').search(s,m.end()); u=x.start() if x else len(s)
                t=s[m.end():u]
                if t.count(a)!=1:
                    if b in t: aynı+=1
                    else: red.append((k,'eski %d kez'%t.count(a),a[:90]+' → '+b[:90]))
                    continue
                if sorted(IS.findall(a))!=sorted(IS.findall(b)): red.append((k,'işaret',a[:90]+' → '+b[:90])); continue
                if '@@' in b: red.append((k,'@@',b[:60])); continue
                S[f]=s[:m.end()]+t.replace(a,b)+s[u:]; n+=1
                if '--goster' in sys.argv: print('%s | %s\n   → %s\n   (%s)'%(k,a[:260].replace('\n','⏎'),b[:260].replace('\n','⏎'),d['sebep'][:110]))
    print('uygulanan',n,'zaten yapılmış',aynı,'reddedilen',len(red)); [print('  RED',*x) for x in red]
    if '--yaz' in sys.argv:
        for f,s in S.items(): open(f,'w',encoding='utf-8').write(s)
if __name__=='__main__': main()
