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
c=np.load('work/oriented01.npy')
datasets=((c,0),(a,0),(b,19))
# The button begins near 69 mm in the 02 longitudinal frame.
# The measured upper edge lies at about 49.5 mm; lower edge at 37.5 mm.
def section(q,z):
 p=q[(abs(q[:,2]-z)<.55)&(q[:,1]<-8),:2].astype(float)
 mid=np.mean(np.quantile(p,[.005,.995],axis=0),axis=0)
 p-=mid
 front=p[(abs(p[:,0])<10)&(p[:,1]<-11.8)]
 slope=np.linalg.lstsq(np.column_stack((front[:,0],np.ones(len(front)))),front[:,1],rcond=None)[0][0]
 angle=np.arctan(slope)
 p=p@np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
 p-=np.mean(np.quantile(p,[.005,.995],axis=0),axis=0)
 theta=np.arctan2(p[:,1],p[:,0]);r=np.linalg.norm(p,axis=1)
 return np.array([(np.median(r[m]) if np.any(m) else np.nan) for t in angles for m in [abs(np.angle(np.exp(1j*(theta-t))))<.075]])

def simplify(points,tolerance):
 a0,a1=points[[0,-1]]
 t=(points-a0)@(a1-a0)/np.sum((a1-a0)**2)
 err=np.linalg.norm(points-(a0+np.clip(t,0,1)[:,None]*(a1-a0)),axis=1)
 i=int(np.argmax(err))
 if err[i]<=tolerance:return points[[0,-1]]
 return np.vstack((simplify(points[:i+1],tolerance)[:-1],simplify(points[i:],tolerance)))

def estimate(z):
 readings=np.array([section(q,z+dz-shift) for q,shift in datasets for dz in [-.45,0,.45]])
 raw=np.nanmedian(readings,axis=0)
 assert np.isfinite(raw).all()
 # Smooth the curved side locally. Preserve straight segments on the flatter side.
 regular=(np.roll(raw,-2)+4*np.roll(raw,-1)+6*raw+4*np.roll(raw,1)+np.roll(raw,2))/16
 idx=np.arange(77,139)
 front=simplify(direction[idx]*regular[idx,None],.19)
 for i in idx:
  ray=direction[i]
  for p,q in zip(front[:-1],front[1:]):
   t,u=np.linalg.solve(np.column_stack([ray,p-q]),p)
   if t>0 and -.000001<=u<=1.000001:
    regular[i]=t
    break
 err=abs(readings-regular)
 print(f'z={z:.1f}: fit deviation median={np.nanmedian(err):.2f} mm / P90={np.nanpercentile(err,90):.2f} mm; front segments={len(front)-1}')
 return regular

mid=estimate(43.5)
reference=np.ptp(direction*mid[:,None],axis=0)
scale=np.array([36.3,28.0])/reference
levels=[0,1,6,11,12]
profiles=[estimate(37.5+z)+.45+(.40 if z in [0,12] else 0) for z in levels]
direction=direction*scale
lo=np.min(direction*mid[:,None],axis=0)
hi=np.max(direction*mid[:,None],axis=0)
print('Caliper-anchored mid-section',hi-lo,'mm; calibration scale',scale)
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
with open('outputs/Karcher-WV50-fit-v5.stl','wb') as f:
 f.write(b'Karcher WV50 12 mm fit test - two shells'.ljust(80,b'\0'))
 f.write(struct.pack('<I',len(t)))
 for a,b,c in t:
  norm=np.cross(b-a,c-a); norm/=np.linalg.norm(norm)
  f.write(struct.pack('<12fH',*norm,*a,*b,*c,0))
print('Raw scan section',np.round(hi-lo,2),'triangles',len(t),'print bounds',np.round(np.ptp(t.reshape(-1,3),axis=0),2))
