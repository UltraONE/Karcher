import numpy as np
from PIL import Image,ImageDraw
q=np.load('work/oriented.npy')
im=Image.new('RGB',(1200,400),'white'); d=ImageDraw.Draw(im)
for i,z in enumerate([22,35,48,60,74,85]):
 p=q[abs(q[:,2]-z)<.55]
 ox=i*195+96;oy=200
 for u,v,_ in p:
  x=int(ox+2.3*u);y=int(oy-2.3*v)
  d.point((x,y),fill='#174d77')
 d.text((ox-25,340),str(z),fill='black'); d.line((ox-90,oy,ox+90,oy),fill='#bbb')
 for sign in [-1,1]:
  part=p[p[:,1]*sign>8];print(z,sign,np.round(np.ptp(part[:,:2],axis=0),1))
im.save('work/sections.png')
