"""Kurulmuş son hâli gösterir: gor.py kod:sayfa[:i..j] … (Türkçe ve Endonezyaca satırlar yan yana)"""
import sys
from ortak import *
from birlestir import yukle,kitap_kur
from uydur import kitap_uydur
T,M=yukle(); S=sayfalar(); C={}
for a in sys.argv[1:]:
    q=a.split(':'); b,s=q[0],int(q[1]); i,j=map(int,q[2].split("..")) if len(q)>2 else (0,99)
    if b not in C: pg,ek=kitap_kur(b,T,M); C[b]=kitap_uydur(b,S[b],pg,ek)
    tr=next(p['metin'] for p in S[b] if p['sayfa']==s)
    for ad,t in (('TR',tr),('ID',C[b][s])):
        L=[l for l in t.split('\n') if l.strip()]; print('==',b,s,ad,len(L))
        for n,l in enumerate(L):
            if i<=n<=j or (i<0 and n-len(L)>=i): print('  %d'%n,l if len(l)<400 else l[:200]+' … '+l[-200:])
