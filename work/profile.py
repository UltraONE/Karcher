import numpy as np
from PIL import Image,ImageDraw
p='outputs/Karcher-02-cleaned.ply'
with open(p,'rb') as f:
 while (line:=f.readline())!=b'end_header\n':
  if line.startswith(b'element vertex'): n=int(line.split()[-1])
 v=np.fromfile(f,'<f4',count=n*6).reshape(-1,6)[:,:3].copy()
mean=v.mean(0)
_,axes=np.linalg.eigh(np.cov(v[::4].T))
q=(v-mean)@axes
np.save('work/oriented.npy',q)
im=Image.new('RGB',(1100,780),'white');d=ImageDraw.Draw(im)
for i,(a,b) in enumerate([(2,1),(2,0),(1,0)]):
 x=q[::4,a]; y=q[::4,b]; ox=270 if i!=2 else 850; oy=190+i*365 if i!=2 else 190
 xx=(x*2+ox).astype(int);yy=(oy-y*2).astype(int)
 arr=np.asarray(im).copy();mask=(xx>=0)&(xx<1100)&(yy>=0)&(yy<780)
 arr[yy[mask],xx[mask]]=(24,85,124);im=Image.fromarray(arr);d=ImageDraw.Draw(im)
 d.text((ox-110,oy+110),f'Axis {a} horizontal, {b} vertical',fill='black')
 d.line((ox-240,oy,ox+240,oy),fill='#bebebe');d.line((ox,oy-140,ox,oy+140),fill='#bebebe')
 for j in range(-100,151,25):
  d.text((ox+j*2,oy+6),str(j),fill='#222222')
im.save('work/projections.png')
