import sys,io,pikepdf
from pikepdf import PdfImage,Name
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
pdf=pikepdf.open(src); seen=set()
for page in pdf.pages:
  for name,raw in list(page.images.items()):
    if raw.objgen in seen: continue
    seen.add(raw.objgen)
    try: im=PdfImage(raw).as_pil_image()
    except Exception as e: continue
    if raw.get('/ImageMask'): continue
    if im.mode not in('RGB','L'): im=im.convert('RGB')
    if max(im.size)>1500: im.thumbnail((1500,1500))
    b=io.BytesIO(); im.save(b,'JPEG',quality=78,optimize=True)
    if len(b.getvalue())>=len(raw.read_raw_bytes()) and im.size==(raw.Width,raw.Height): continue
    raw.write(b.getvalue(),filter=Name.DCTDecode)
    raw.Width,raw.Height=im.size; raw.ColorSpace=Name.DeviceRGB if im.mode=='RGB' else Name.DeviceGray; raw.BitsPerComponent=8
    for k in ('/DecodeParms','/Decode'):
      if k in raw: del raw[k]
    if '/SMask' in raw and (raw.SMask.Width,raw.SMask.Height)!=im.size:
      sm=PdfImage(raw.SMask).as_pil_image().convert('L').resize(im.size)
      import zlib; raw.SMask.write(zlib.compress(sm.tobytes()),filter=Name.FlateDecode); raw.SMask.Width,raw.SMask.Height=im.size
      if '/DecodeParms' in raw.SMask: del raw.SMask['/DecodeParms']
pdf.save(dst,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate)
