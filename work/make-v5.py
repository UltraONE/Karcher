from pathlib import Path
s=Path('work/design-v4.py').read_text()
start=s.index('def consensus')
end=s.index('required=')
s=s[:start]+'''c=np.load('work/oriented01.npy')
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
 return np.array([np.median(r[abs(np.angle(np.exp(1j*(theta-t))))<.061]) for t in angles])

def simplify(points,tolerance):
 a0,a1=points[[0,-1]]
 t=(points-a0)@(a1-a0)/np.sum((a1-a0)**2)
 err=np.linalg.norm(points-(a0+np.clip(t,0,1)[:,None]*(a1-a0)),axis=1)
 i=int(np.argmax(err))
 if err[i]<=tolerance:return points[[0,-1]]
 return np.vstack((simplify(points[:i+1],tolerance)[:-1],simplify(points[i:],tolerance)))

def estimate(z):
 readings=np.array([section(q,z+dz-shift) for q,shift in datasets for dz in [-.45,0,.45]])
 raw=np.median(readings,axis=0)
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
 print(f'z={z:.1f}: fit deviation median={np.median(err):.2f} mm / P90={np.percentile(err,90):.2f} mm; front segments={len(front)-1}')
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
''' +s[end:]
# Assemble the two halves end for end in the existing print layout.
s=s.replace('fit-v4','fit-v5')
Path('work/design-v5.py').write_text(s)
Path('work/viewer-v5.py').write_text(Path('work/viewer-v4.py').read_text().replace('fit-v4','fit-v5'))
