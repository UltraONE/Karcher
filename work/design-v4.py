import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import numpy as np
a=np.load('work/oriented.npy')
b=np.load('work/oriented03.npy')
angles=np.arange(144)*2*np.pi/144
dirs=np.column_stack([np.cos(angles),np.sin(angles)])
def strip(q,z):
 p=q[(abs(q[:,2]-z)<.65)&(q[:,1]<-8),:2]
 lo,hi=np.quantile(p,[.005,.995],axis=0)
 p=p-(lo+hi)/2
 th=np.arctan2(p[:,1],p[:,0])
 rs=np.linalg.norm(p,axis=1)
 out=[]
 for angle in angles:
  mask=np.abs(np.angle(np.exp(1j*(th-angle))))<np.deg2rad(4)
  out.append(np.median(rs[mask]) if mask.any() else np.nan)
 return np.array(out),hi-lo

N=len(angles)
direction=dirs
def consensus(z):
 profiles=[]
 for dz in (-0.65,0,0.65):
  profiles.extend([strip(a,z+dz)[0],strip(b,z+dz-20)[0]])
 raw=np.nanmedian(profiles,axis=0)
 assert np.isfinite(raw).all()
 # Local median removes isolated samples without smoothing across the section.
 return np.median([np.roll(raw,-1),raw,np.roll(raw,1)],axis=0)

mid=consensus(45)
reference=np.ptp(direction*mid[:,None],axis=0)
# Caliper dimensions anchor the middle cross-section; scans supply shape and taper.
scale=np.array([36.3,28.0])/reference
unscaled_direction=direction.copy()
direction=direction*scale
levels=[0,1,6,11,12]
profiles=[consensus(39+z)+.40+(.45 if z in [0,12] else 0) for z in levels]
lo=np.min(direction*mid[:,None],axis=0)
hi=np.max(direction*mid[:,None],axis=0)
print('Caliper-anchored mid-section',hi-lo,'mm')
required=np.max(profiles,axis=0)+3.4
# Use a symmetric outer ellipse that clears the scan-derived bore at every angle.
semi_axes=np.array([22.0,18.0])
ellipse=1/np.sqrt(np.sum((direction/semi_axes)**2,axis=1))
outer=ellipse*max(1.0,float(np.max(required/ellipse)))
assert np.min(outer-np.max(profiles,axis=0))>=3.39

def half(start,offset):
 idx=np.arange(start,start+N//2+1)%N
 rings=[];faces=[]
 for z,r in zip(levels,profiles):
  for radius in (r,outer):
   for x,y in direction[idx]*radius[idx,None]:
    rings.append((x+offset,y,z))
 m=len(idx)
 def v(k,j,i):return k*2*m+j*m+i
 def quad(a,b,c,d):faces.extend(((a,b,c),(a,c,d)))
 for i in range(m-1):
  quad(v(0,0,i),v(0,0,i+1),v(0,1,i+1),v(0,1,i))
  t=len(levels)-1
  quad(v(t,0,i),v(t,1,i),v(t,1,i+1),v(t,0,i+1))
  for k in range(t):
   quad(v(k,0,i),v(k+1,0,i),v(k+1,0,i+1),v(k,0,i+1))
   quad(v(k,1,i),v(k,1,i+1),v(k+1,1,i+1),v(k+1,1,i))
 for k in range(len(levels)-1):
  quad(v(k,0,0),v(k,1,0),v(k+1,1,0),v(k+1,0,0))
  i=m-1
  quad(v(k,0,i),v(k+1,0,i),v(k+1,1,i),v(k,1,i))
 xyz=np.array(rings); f=np.array(faces)
 tri=xyz[f]
 vol=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6
 if vol<0:f=f[:,::-1]
 edges=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
 assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2)
 return xyz[f]

t=np.concatenate([half(0,0),half(N//2,51)])
with open('outputs/Karcher-WV50-fit-v4.stl','wb') as f:
 f.write(b'Karcher WV50 12 mm fit test - two shells'.ljust(80,b'\0'))
 f.write(struct.pack('<I',len(t)))
 for a,b,c in t:
  norm=np.cross(b-a,c-a); norm/=np.linalg.norm(norm)
  f.write(struct.pack('<12fH',*norm,*a,*b,*c,0))
print('Raw scan section',np.round(hi-lo,2),'triangles',len(t),'print bounds',np.round(np.ptp(t.reshape(-1,3),axis=0),2))
