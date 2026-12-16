import numpy as np
for name in ['oriented','oriented03','oriented01']:
 try:q=np.load('work/'+name+'.npy')
 except FileNotFoundError:continue
 print(name)
 for z in range(22,94,2):
  strip=q[(abs(q[:,2]-z)<.65)&(q[:,1]<-7)&(q[:,1]>-44)]
  if not len(strip):continue
  c=np.median(strip[:,0]); middle=strip[abs(strip[:,0]-c)<3,1]
  if len(middle):print(z,round(np.quantile(middle,.99),2),end=' | ')
 print()
