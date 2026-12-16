import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

q=np.load('work/oriented.npy')
section=q[(abs(q[:,2]-48)<.65)&(q[:,1]<-8),:2]
lo=section.min(0); hi=section.max(0); center=(lo+hi)/2
N=144
angles=np.arange(N)*2*np.pi/N
direction=np.column_stack((np.cos(angles),np.sin(angles)))
def raw_radii(z):
 points=q[(abs(q[:,2]-z)<.65)&(q[:,1]<-8),:2]-center
 theta=np.arctan2(points[:,1],points[:,0])
 r=np.linalg.norm(points,axis=1)
 samples=[]
 for angle in angles:
  delta=np.angle(np.exp(1j*(theta-angle)))
  samples.append(np.median(r[np.abs(delta)<np.deg2rad(5)]))
 samples=np.array(samples)
 good=np.isfinite(samples)
 assert good.sum()>130
 samples=np.interp(angles,angles[good],samples[good],period=2*np.pi)
 return .2*np.roll(samples,1)+.6*samples+.2*np.roll(samples,-1)

def radii(z):
 averaged=np.median([raw_radii(z+dz) for dz in [-2,-1,0,1,2]],axis=0)
 mirrored=averaged[(N//2-np.arange(N))%N]
 symmetric=(averaged+mirrored)/2
 spectrum=np.fft.rfft(symmetric)
 spectrum[7:]=0
 fitted=np.fft.irfft(spectrum,n=N)
 assert np.max(np.abs(fitted-fitted[(N//2-np.arange(N))%N]))<1e-9
 return fitted

levels=[0,1,6,11,12]
profiles=[radii(42+z)+.35+(.45 if z in [0,12] else 0) for z in levels]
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
with open('outputs/Karcher-WV50-fit-v2.stl','wb') as f:
 f.write(b'Karcher WV50 12 mm fit test - two shells'.ljust(80,b'\0'))
 f.write(struct.pack('<I',len(t)))
 for a,b,c in t:
  norm=np.cross(b-a,c-a); norm/=np.linalg.norm(norm)
  f.write(struct.pack('<12fH',*norm,*a,*b,*c,0))
print('Raw scan section',np.round(hi-lo,2),'triangles',len(t),'print bounds',np.round(np.ptp(t.reshape(-1,3),axis=0),2))
