import numpy as np
from pathlib import Path
def load(path):
 with open(path,'rb') as f:
  while (line:=f.readline())!=b'end_header\n':
   if line.startswith(b'element vertex'):n=int(line.split()[-1])
  v=np.fromfile(f,'<f4',count=n*6).reshape(-1,6)[:,:3].copy()
 mid=v.mean(0)
 _,axes=np.linalg.eigh(np.cov(v[::4].T))
 return v,mid,axes
a=np.load('work/oriented.npy')
v,mid,axes=load('/Users/macbookprom1/Downloads/Karcher/Mesh_Karcher Window-PLY-03.ply')
b=(v-mid)@axes
rng=np.random.default_rng(29)
target=a[rng.choice(len(a),10000,False)].astype(np.float32)
source=b[rng.choice(len(b),3800,False)].astype(np.float32)
def nearest(x,y):
 norms=np.sum(y*y,axis=1)
 indices=[]; distances=[]
 for i in range(0,len(x),256):
  q=x[i:i+256]
  d=norms[None,:]-2*q@y.T
  j=d.argmin(1)
  indices.extend(j);distances.extend(np.linalg.norm(y[j]-q,axis=1))
 return y[indices],np.array(distances)
def rigid(x,y):
 cm=x.mean(0);ct=y.mean(0)
 u,s,w=np.linalg.svd((x-cm).T@(y-ct))
 flip=np.eye(3);flip[-1,-1]=np.linalg.det(u@w)
 r=(u@flip@w).astype(np.float32)
 return r,ct-cm@r
options=[]
for i in (-1,1):
 for j in (-1,1):
  for k in (-1,1):
   r=np.diag([i,j,k]).astype(np.float32);t=np.zeros(3,np.float32)
   for _ in range(11):
    x=source@r+t
    y,dist=nearest(x,target)
    mask=dist<np.percentile(dist,80)
    rr,tt=rigid(x[mask],y[mask]);r=r@rr;t=t@rr+tt
   options.append((np.median(dist),r,t))
   print(i,j,k,np.round(np.percentile(dist,[50,90]),2),flush=True)
_,r,t=min(options,key=lambda z:z[0])
target=a[rng.choice(len(a),35000,False)].astype(np.float32)
for _ in range(17):
 x=source@r+t
 y,d=nearest(x,target)
 mask=d<np.percentile(d,85)
 rr,tt=rigid(x[mask],y[mask]);r=r@rr;t=t@rr+tt
print('aligned residual (sampled nearest neighbor):',np.percentile(d,[50,75,90,95]))
np.save('work/oriented03.npy',b@r+t)
