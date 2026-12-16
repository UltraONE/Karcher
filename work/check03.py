import numpy as np
from PIL import Image,ImageDraw
a=np.load('work/oriented.npy');b=np.load('work/oriented03.npy')
im=Image.new('RGB',(1200,680),'white');d=ImageDraw.Draw(im)
for j,z in enumerate([30,42,48,54,60,70]):
 for i,q in enumerate([a,b]):
  p=q[(abs(q[:,2]-z)<.6)&(q[:,1]<-8)]
  xx=100+j%3*390+i*158
  yy=j//3*325+60
  for u,v,_ in p:d.point((int(xx+3*u),int(yy-3*v)),fill=['#174d77','#c14c32'][i])
  print(z,i, np.round(np.quantile(p[:,:2], [.005,.995],axis=0),2))
 d.text((j%3*390+35,j//3*325+260),f'section {z}: 02 left, 03 right',fill='black')
im.save('work/check03.png')
