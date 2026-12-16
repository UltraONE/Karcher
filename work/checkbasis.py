import numpy as np
for path in ['outputs/Karcher-02-cleaned.ply','/Users/macbookprom1/Downloads/Karcher/Mesh_Karcher Window-PLY-03.ply']:
 with open(path,'rb') as f:
  while (s:=f.readline())!=b'end_header\n':
   if s.startswith(b'element vertex'): n=int(s.split()[-1])
  a=np.fromfile(f,'<f4',count=n*6).reshape(-1,6)
 _,axes=np.linalg.eigh(np.cov(a[::4,:3].T));print(np.linalg.det(axes),np.linalg.norm(a[::100,3:],axis=1)[:12])
