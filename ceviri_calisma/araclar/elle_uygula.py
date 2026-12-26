"""Doğrulanmış sayfa düzeltmelerini iş akışı günlüğünden elle.json'a alır: elle_uygula.py wf_… [--yaz]
Şart: 'eski' sayfada birebir ve tek geçer."""
import sys,glob
from ortak import *
from birlestir import yukle,kitap_kur
from uydur import kitap_uydur
T,M=yukle(); S=sayfalar(); C={}; f=CAL+'/elle.json'; E=json.load(open(f)); n=0
def sayfa(b,s):
    if b not in C: pg,ek=kitap_kur(b,T,M); C[b]=kitap_uydur(b,S[b],pg,ek)
    return C[b][s]
for r in [a for a in sys.argv[1:] if a.startswith('wf_')]:
    et={}
    for l in open(glob.glob('/root/.claude/projects/-home-user-endonezyaca/*/subagents/workflows/%s/journal.jsonl'%r)[0]):
        e=json.loads(l)
        if e.get('type')=='started': et[e['agentId']]=e.get('label') or ''
        elif e.get('type')=='result' and et.get(e['agentId'],'').startswith('doğrulama') and isinstance(e.get('result'),dict):
            for d in e['result']['duzeltmeler']:
                print('%s\n  ESKİ %s\n  YENİ %s\n  (%s)'%(', '.join(d['yerler']),d['eski'][:600],d['yeni'][:600],d['sebep'][:330]))
                for y in d['yerler']:
                    b,s=y.split(':')[:2]; s=int(s); t=sayfa(b,s)
                    if [b,s,d['eski'],d['yeni']] in E: continue
                    if t.count(d['eski'])!=1: print('  RED',y,t.count(d['eski'])); continue
                    if re.findall('[%s]+'%ARC,d['eski'])!=re.findall('[%s]+'%ARC,d['yeni']): print('  RED Arapça',y); continue
                    C[b][s]=t.replace(d['eski'],d['yeni']); E.append([b,s,d['eski'],d['yeni']]); n+=1
print('eklenen',n,'toplam',len(E))
if '--yaz' in sys.argv: json.dump(E,open(f,'w'),ensure_ascii=False,indent=1)
