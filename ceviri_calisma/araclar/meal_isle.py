"""esitleme/meal_*.id.txt içindeki nihai mealleri 00_meal parçalarına işler."""
import glob,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from denetle import oku,P
D=os.path.dirname(P); Y={}
for f in sorted(glob.glob(D+'/esitleme/meal_*.id.txt')):
    d,_=oku(f); Y.update({k:v for k,v in d.items() if v})
n=0
for f in sorted(glob.glob(P+'/00_meal_*.id.txt')):
    d,s=oku(f); c=False
    for k in s:
        if k in Y and d[k]!=Y[k]: d[k]=Y[k]; c=True; n+=1
    if c: open(f,'w').write('\n'.join('@@%s\n%s'%(k,d[k]) for k in s)+'\n')
print('işlenen',len(Y),'değişen',n)
