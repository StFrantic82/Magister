import os, json, numpy as np
from PIL import Image
U='/mnt/user-data/uploads'; M='/home/claude/magister'
ups={}
for f in os.listdir(U):
  try:
    im=Image.open(os.path.join(U,f)); ups.setdefault(im.size,[]).append(f)
  except: pass
def vec(im,size=(48,64)):
  return np.asarray(im.convert('RGB').resize(size,Image.BILINEAR),dtype=float)
groups={'cards':[f'cards/{i}.webp' for i in range(1,81)]+['cards/back1.webp','cards/back2.webp','cards/back3.webp'],
 'book':[f'book/{i}.webp' for i in range(1,25)]+['book/back.webp'],
 'rect':[f'rect/{k}.webp' for k in ['1a','1b','2a','2b','3a','3b','4a','4b','5a','5b','back']],
 'obj':[f'obj/{k}.webp' for k in ['A1','A2','B1','B2','C1','C2','D1','D2']],
 'city':['city/'+f for f in sorted(os.listdir(M+'/city'))],
 'let':['let/'+f for f in sorted(os.listdir(M+'/let'))],
 'tok':['tok/'+f for f in ['vp1.webp','vp2.webp','vp_back.webp','playerboard.webp','board.webp','country_back.webp']+[f'country_{c}.webp' for c in ['ita','fra','eng','por','spa','ger','byz','mor','slk']]+['const_artist.webp','const_merchant.webp','const_noble.webp','const_religious.webp','bologna_back.webp','vp3.webp']]}
res={}
cands=[(s,f) for s,fs in ups.items() for f in fs if s[0]*s[1]>=60000]
for g,files in groups.items():
  for a in files:
    A=Image.open(os.path.join(M,a)); ar=A.size[0]/A.size[1]
    va=vec(A)
    best=None
    for s,f in cands:
      if abs(s[0]/s[1]-ar)>0.06 or s[0]<=A.size[0]: continue
      d=np.mean((vec(Image.open(os.path.join(U,f)))-va)**2)
      if best is None or d<best[0]: best=(d,f,s)
    res[a]=best and (round(best[0],1),best[1],best[2])
json.dump(res,open('match.json','w'),indent=0)
for a,b in res.items(): print(a,b)
