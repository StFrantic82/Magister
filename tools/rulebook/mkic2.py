import json, sys
import numpy as np
from PIL import Image
from collections import deque
m=json.load(open('/home/claude/pnp/match.json'))
def src(c): return Image.open('/mnt/user-data/uploads/'+m[f'cards/{c}.webp'][1]).convert('RGB')
BOX={
 'choice':(61,(47,36,130,122)),
 'cap_any':(36,(46,164,139,262)),
 'cap_A':(37,(46,253,139,351)),
 'cap_M':(50,(46,238,139,336)),
 'cap_N':(42,(46,336,139,434)),
 'cap_R':(44,(46,256,139,354)),
 'per':(42,(46,36,128,169)),
 'hire2':(43,(40,130,138,239)),
 'hire4':(63,(40,33,138,189)),
 'elim':(47,(48,35,128,181)),
 'pfree':(44,(43,31,137,213)),
 'ribbons':(36,(25,715,150,815)),
}
def clean(im, ref=None, tol=40):
    a=np.array(im).astype(int); h,w,_=a.shape
    if ref is None: ref=a[2,2]
    d=np.abs(a-np.array(ref)).sum(2)<tol
    seen=np.zeros((h,w),bool); q=deque()
    for x in range(w):
        for y in (0,h-1): q.append((y,x))
    for y in range(h):
        for x in (0,w-1): q.append((y,x))
    while q:
        y,x=q.popleft()
        if not(0<=y<h and 0<=x<w) or seen[y,x] or not d[y,x]: continue
        seen[y,x]=True; q.extend([(y+1,x),(y-1,x),(y,x+1),(y,x-1)])
    al=np.where(seen,0,255).astype('uint8')
    out=Image.fromarray(np.dstack([a.astype('uint8'),al]),'RGBA')
    bb=out.getbbox(); return out.crop(bb)
if __name__=='__main__':
    for k,(c,b) in BOX.items():
        if b is None: continue
        im=src(c).crop(b)
        im.save(f'/tmp/raw_{k}.png')
        clean(im).save(f'/home/claude/rulebook/ic2/{k}.png')
