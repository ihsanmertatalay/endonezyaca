"""Birim/meal gösterir: bir.py 5250 7308 M447 … (parça adı, aslı, çevirisi). bir.py --ara 'regex' : çevirilerde arar; bir.py --aratr 'regex' : aslında arar."""
from parca import *
from denetle import oku
import glob
Y={}
for f in sorted(glob.glob(P+'/*.id.txt')):
    for k,v in oku(f)[0].items(): Y[k]=(os.path.basename(f)[:-7],v)
TR={}
for f in glob.glob(P+'/*.tr.txt'):
    for k,v in oku(f)[0].items(): TR[k]=v
def goster_(k):
    a,v=Y.get(k,('?','')); print('=== %s (%s)\nTR: %s\nID: %s'%(k,a,re.sub(r'(?m)^#.*\n?','',TR.get(k,'')).strip(),v))
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0] in('--ara','--aratr'):
        n=0
        for k in sorted(Y,key=lambda x:(not x.isdigit(),int(re.sub(r'\D','',x)))):
            t=Y[k][1] if a[0]=='--ara' else TR.get(k,'')
            for m in re.finditer(a[1],t):
                n+=1
                if n<=80: print(k,Y[k][0],'|',t[max(0,m.start()-70):m.end()+70].replace('\n','⏎'))
        print('toplam',n)
    else:
        for k in a: goster_(k)
