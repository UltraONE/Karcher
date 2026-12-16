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
for shift in range(8,25,2):
 deltas=[]
 for z in (40,44,48,52,56):
  f,_=strip(a,z);g,_=strip(b,z-shift)
  deltas.extend(abs(f-g)[np.isfinite(f-g)])
 print(shift,np.round(np.percentile(deltas,[50,90]),2))
for z in (42,48,54):
 f,x=strip(a,z);g,y=strip(b,z-16)
 print(z,x,y,np.isfinite(g).sum(),np.round(np.nanpercentile(abs(f-g),[50,90,100]),2))
