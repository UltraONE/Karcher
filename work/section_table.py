exec(open('work/consensus.py').read().split('for shift in range')[0])
c=np.load('work/oriented01.npy')
zvals=[38,41,44,47,50]
for name,q,shift in [('01',c,0),('02',a,0),('03',b,19)]:
 print(name)
 for z in zvals:
  r,d=strip(q,z-shift)
  p=dirs*r[:,None]
  print(z, d.round(2), 'plate',[(i,round(np.min(p[np.abs(p[:,0]-i)<1.15,1]),2)) for i in [-15,-12,-9,-6,0,6,9,12,15] if np.any(np.abs(p[:,0]-i)<1.15)])
