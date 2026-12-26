"""Denetlenmiş dilim çevirilerini iş akışı günlüğünden dilim_elle.json'a alır: dilim_uygula.py wf_… [--yaz]
Şart: dilim plan.json'da var, ⟦…⟧ işaretleri ham çeviridekiyle aynı ve aynı sırada."""
import sys,re,json,glob
from birlestir import *
IS=re.compile(r'⟦[^⟧]*⟧')
T,M=yukle(); VAR={tuple(p) for es in PLAN.values() for e in es if e['t']!='sep' for p in e['p']}; Y=dict(DILIM); DILIM.clear()
for r in [a for a in sys.argv[1:] if a.startswith('wf_')]:
    et={}
    for l in open(glob.glob('/root/.claude/projects/-home-user-endonezyaca/*/subagents/workflows/%s/journal.jsonl'%r)[0]):
        e=json.loads(l)
        if e.get('type')=='started': et[e['agentId']]=e.get('label') or ''
        elif e.get('type')=='result' and et.get(e['agentId'],'').startswith('dilimdenetim') and isinstance(e.get('result'),dict):
            for d in e['result']['dilimler']:
                k=tuple(map(int,re.findall(r'\d+',d['dilim'])))
                if k not in VAR: print('RED dilim yok',k); continue
                h=dilim(*k,T)[0]; y=d['yeni'].strip('\n')
                if IS.findall(h)!=IS.findall(y): print('RED işaret',k,IS.findall(h),IS.findall(y)); continue
                if h.strip()==y.strip(): continue
                Y[k]=y; print('%d,%d,%d\n  TR %s\n  ESKİ %s\n  YENİ %s\n  (%s)'%(*k,' '.join(w for w,_ in toks(U[k[0]]['metin'])[k[1]:k[2]])[:400],h.replace('\n','⏎')[:500],y.replace('\n','⏎')[:500],d['sebep'][:160]))
print(len(Y),'dilim')
if '--yaz' in sys.argv: json.dump([[list(k),t] for k,t in sorted(Y.items())],open(DE,'w'),ensure_ascii=False,indent=1)
