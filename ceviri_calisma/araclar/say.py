"""Bir Türkçe kalıbın geçtiği birimlerde Endonezyaca karşılık adaylarını sayar: say.py"""
from parca import *
from birlestir import yukle
from collections import Counter
TT,M=yukle(); ix={u['id']:u for u in U}
def say(tr,*ids,fl=re.I):
    c=Counter(); ek=[]
    for i,t in TT.items():
        if not isinstance(i,int): continue
        if tr and not re.search(tr,ix[i]['metin'],fl): continue
        h=0
        for a in ids:
            n=len(re.findall(a,t,re.I)); 
            if n: c[a]+=n; h=1
        if tr and not h: ek.append(i)
    print('*',tr,'|',dict(c),'| hiçbiri:',len(ek),ek[:12]); return ek
if __name__=='__main__':
    say('ilmelyak|aynelyak|hakkalyak|ilm-el yak|ilmel',r'\bilmulyakin',r'\bilmul yaqin',r'\bainulyakin',r'\bainul yaqin',r'hakulyakin|haqqulyakin|haqqulyaqin',r'haqqul yaqin')
    say('karine',r'\bkarinah',r'\bqarinah')
    say('Hürriyet',r'Era Kebebasan',r'masa Kebebasan','zaman Kebebasan')
    say('icma',r"\bijma\b",r"\bijma'",r'\bijmak')
    say('mahkeme-i k[üu]bra|mahkeme-i ekber',r'pengadilan agung',r'pengadilan akbar',r'pengadilan besar',r'mahkamah terbesar',r'pengadilan terbesar','mahkamah')
    say('ehl-i sefahet|sefih',r'foya-foya',r'ahli maksiat','kebejatan','kemaksiatan')
    say('sefahet-i mutlaka',r'kemaksiatan mutlak',r'foya')
    say('k[ıi]yas',r'\bqiyas',r'\bkias\b',r'kiaskan','analogi','perbandingan')
    say('Meşihat|Bâb-ı Meşihat|Meşîhat',r'Masyikhah',r'Syekhul Islam')
    say('fedai',r'berani mati',r'pejuang',r'rela berkorban')
    say('kahhar',r'Maha Perkasa',r'Maha Menundukkan',r'Maha Mengalahkan','al-Qahhar','Mahaperkasa')
    say('lümme-i şeyt',r'lammah',r'titik bisikan','bisikan setan')
    say('t[ıi]ls[ıi]m',r'misteri',r'talisman','teka-teki')
    say('sâlise|âşire',r'satuan ket',r'kesepuluh','asyirah')
    say('şuunat|şuûnat|şe\'n-i|şuun',r"syu'un",r'perihal')
    say('beş para',r'lima para',r'lima sen','sepeser')
    say('k[ıi]yye',r'okka',r'k[iı]yye')
    say('hikmet-i cedide|felsefe-i cedide',r'modern','baru')
    say('sinek kanad|cenah-ı bauza|sineğin kanad',r'sayap nyamuk',r'sayap lalat')
    say('fezleke',r'ikhtisar',r'simpulan ringkas')
    say('divan-ı riyaset',r'dewan kepresidenan',r'dewan pimpinan')
    say('Arkadaş!|arkadaş!',r'Wahai kawan',r'Sahabat!','Kawan!')
    say('Birisi:',r'Yang pertama:',r'Yang satu:','Salah satunya:')
    say('lâzım-ı zât',r'kelaziman',r'keniscayaan')
    say('emniyet',r'sifat amanah',r'rasa aman',r'keamanan')
    say('cerbeze',r'silat lidah',r'kelicikan',)
    say('suç mevzuu',r'pokok tindak pidana',r'pokok kejahatan')
    say(None,r'jenius',r'genius',r'risih',r'\brisi\b','adat-istiadat','adat istiadat')
