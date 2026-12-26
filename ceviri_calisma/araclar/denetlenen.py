"""İş akışı günlüklerinden redaksiyonu bitmiş parçaları bulur."""
import glob,json,os,re
J='/root/.claude/projects/-home-user-endonezyaca/*/subagents/workflows/*/journal.jsonl'
def bitenler():
    r=set()
    for f in glob.glob(J):
        lab={}
        for l in open(f,encoding='utf-8'):
            try: o=json.loads(l)
            except ValueError: continue
            if o.get('type')=='started': lab[o['agentId']]=o.get('label','')
            elif o.get('type')=='result' and o.get('result') and lab.get(o['agentId'],'').startswith(('denetim','redaksiyon')): r.add(lab[o['agentId']].split()[-1])
    return r
if __name__=='__main__':
    import collections
    print(sorted(collections.Counter(re.sub(r'_\w*\d+$','',x) for x in bitenler()).items()))
