"""Birimin Türkçesini ve (varsa) mevcut çevirisini gösterir: goster.py <birim_no> ..."""
import sys,glob,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from denetle import oku,P
import json
U=json.load(open(os.path.dirname(P)+'/birimler.json'))
want=set(sys.argv[1:]); T={}
for f in glob.glob(P+'/*.id.txt'):
    s=open(f,encoding='utf-8').read()
    if any('@@%s\n'%w in s for w in want):
        d,_=oku(f); T.update({k:v for k,v in d.items() if k in want})
for w in sys.argv[1:]:
    print('=== %s TR ===\n%s\n=== %s ID ===\n%s\n'%(w,U[int(w)]['metin'],w,T.get(w,'(henüz çevrilmedi)')))
