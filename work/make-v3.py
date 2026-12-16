from pathlib import Path
base=Path('work/design-v2.py').read_text()
start=base.index('q=np.load')
end=base.index('required=')
util=Path('work/consensus.py').read_text().split('for shift in range')[0]
base=base[:start]+util+'''
N=len(angles)
direction=dirs
def consensus(z):
 profiles=[]
 for dz in (-1,0,1):
  profiles.extend([strip(a,z+dz)[0],strip(b,z+dz-20)[0]])
 raw=np.nanmedian(profiles,axis=0)
 assert np.isfinite(raw).all()
 raw=(raw+raw[(N//2-np.arange(N))%N])/2
 f=np.fft.rfft(raw)
 f[9:]=0
 return np.fft.irfft(f,n=N)

mid=consensus(48)
reference=np.ptp(direction*mid[:,None],axis=0)
# Caliper dimensions anchor the middle cross-section; scans supply shape and taper.
scale=np.array([36.3,28.0])/reference
unscaled_direction=direction.copy()
direction=direction*scale
levels=[0,1,6,11,12]
profiles=[consensus(42+z)+.40+(.45 if z in [0,12] else 0) for z in levels]
lo=np.min(direction*mid[:,None],axis=0)
hi=np.max(direction*mid[:,None],axis=0)
print('Caliper-anchored mid-section',hi-lo,'mm')
''' +base[end:]
base=base.replace('Karcher-WV50-fit-v2.stl','Karcher-WV50-fit-v3.stl')
Path('work/design-v3.py').write_text(base)
p=Path('work/viewer-v2.py').read_text().replace('fit-v2','fit-v3')
Path('work/viewer-v3.py').write_text(p)
