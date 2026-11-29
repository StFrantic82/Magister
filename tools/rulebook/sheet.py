import sys,glob
from PIL import Image
pre=sys.argv[1]
fs=sorted(glob.glob(pre+'_p*.png'),key=lambda f:int(f.split('_p')[-1][:-4]))
ims=[Image.open(f) for f in fs]
for i in ims:i.thumbnail((420,600))
cols=6;rows=(len(ims)+cols-1)//cols
c=Image.new('RGB',(cols*425,rows*600),'#444')
for k,i in enumerate(ims):c.paste(i,((k%cols)*425,(k//cols)*600))
c.save(pre+'_sheet.png');print(len(ims),'pages')
