from pathlib import Path
import json
import numpy as np
from scipy.spatial import ConvexHull

root = Path(__file__).resolve().parents[1]
work, out = root / 'work', root / 'outputs'
scan = np.load(work / 'oriented.npy')
comparison = np.load(work / 'oriented01.npy')
local = np.load(work / 'oriented03.npy')
local[:, 2] += 19   # Local registration around the handle, not for the cradle.
base_scans = (scan, comparison)

faces = []
checks = []

def patch(vertices, indices, color, moving=0):
    for face in indices:
        faces.append([*(v for i in face for v in vertices[i]), color, moving])

def box(lo, hi, color):
    x,y,z = lo
    X,Y,Z = hi
    v = [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    patch(v, [(0,2,1),(0,3,2),(4,5,6),(4,6,7),
              (0,1,5),(0,5,4),(1,2,6),(1,6,5),
              (2,3,7),(2,7,6),(3,0,4),(3,4,7)], color)
    checks.append(('box', np.array(lo), np.array(hi)))

def cyl(start, end, radius, color, moving=0, bore=0):
    a, b = np.array(start,float), np.array(end,float)
    axis = (b-a)/np.linalg.norm(b-a)
    u = np.cross(axis, (1,0,0) if abs(axis[1]) > .9 else (0,1,0))
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    n = 28
    unit = [np.cos(t)*u+np.sin(t)*v for t in np.linspace(0,2*np.pi,n,endpoint=False)]
    rings = [[origin+r*d for d in unit] for r in (radius,bore) for origin in (a,b)]
    vertices = sum(rings, [])
    idx = []
    for i in range(n):
        j=(i+1)%n
        idx += [(i,j,j+n),(i,j+n,i+n)]
        if bore:
            idx += [(i,i+2*n,j+2*n),(i,j+2*n,j),
                    (i+n,j+n,j+3*n),(i+n,j+3*n,i+3*n),
                    (i+2*n,i+3*n,j+3*n),(i+2*n,j+3*n,j+2*n)]
        else:
            idx += [(i,j,2*n),(i+n,3*n,j+n)]
    patch(vertices,idx,color,moving)

def polygon_rings(rings, color, cap=False):
    n = len(rings[0])
    ids = []
    for j in range(len(rings)-1):
        a,b = j*n,(j+1)*n
        for i in range(n):
            k=(i+1)%n
            ids += [(a+i,a+k,b+k),(a+i,b+k,b+i)]
    if cap:
        ids.extend((0,i+1,i) for i in range(1,n-1))
        a=(len(rings)-1)*n
        ids.extend((a,a+i,a+i+1) for i in range(1,n-1))
    patch(np.vstack(rings),ids,color)

# Use a convex entry envelope of both complete heel scans. Offset support
# lines outward and intersect adjacent lines to get a constant clearance.
heel = np.vstack([q[q[:,2]>=117,:2] for q in base_scans])
hull = ConvexHull(heel)
ring = heel[hull.vertices]
vectors = np.roll(ring,-1,axis=0)-ring
normals = vectors[:,[1,0]]*[1,-1]
normals /= np.linalg.norm(normals,axis=1)[:,None]
constants = np.einsum('ij,ij->i',normals,ring)
def outline(offset):
    return np.array([np.linalg.solve(normals[[i-1,i]],constants[[i-1,i]]+offset)
                     for i in range(len(ring))])
def layer(xy,z):
    return np.column_stack((xy,np.full(len(xy),z)))

inner, outer = outline(2.0), outline(6.0)
blue, green, orange, black = '#236b80','#087e65','#df6a24','#33464d'
polygon_rings([layer(inner,132),layer(inner,117),layer(outer,117),
               layer(outer,136),layer(outer,132),layer(inner,132)],blue)
polygon_rings([layer(outer,132),layer(outer,136)],blue,True)
pad_top=[]
for x,y in [(-18,18),(18,17),(0,18)]:
    z=max(a[(a[:,0]-x)**2+(a[:,1]-y)**2<=25,2].max() for a in base_scans)+.35
    pad_top.append(round(z,2))
    cyl((x,y,z),(x,y,132),5,green)

# Bridge behind grip, with two fixed ears and a one-piece swing gate.
box((-11,-55,62),(11,-48,136),blue)
box((-33,-55,62),(33,-47,71),blue)
for x,X in [(-32,-24),(24,32)]:
    box((x,-48,62),(X,5,70),blue)
cyl((28,-2,66),(28,10,66),4.5,black)
cyl((-28,-1,66),(-28,9,66),4,black)
cyl((28,4,66),(-28,4,66),3.2,orange,1)
# The pole and external sleeve are clearance envelopes, with no internal
# latch dimensions inferred from the photos.
cyl((0,-26,136),(0,-26,180),18,green,bore=12)
box((-13,-52,132),(13,-11,142),blue)
cyl((0,-26,161),(0,-26,238),16,black)

def box_distance(q,lo,hi):
    d=np.maximum(lo-q,q-hi)
    return np.linalg.norm(d.clip(0),axis=1)+np.minimum(d.max(1),0)
def cylinder_distance(q,y,z,Z,r):
    d=np.column_stack((np.hypot(q[:,0],q[:,1]-y)-r,np.maximum(z-q[:,2],q[:,2]-Z)))
    return np.linalg.norm(d.clip(0),axis=1)+np.minimum(d.max(1),0)
def gate_distance(q,angle):
    p=q-[28,4,66]
    u=np.array([-np.cos(angle),0,-np.sin(angle)])
    projection=np.clip(p@u,0,56)
    return np.linalg.norm(p-projection[:,None]*u,axis=1)-3.2

def crop(q,xlo,xhi,ylo,yhi,zlo,zhi):
    return q[(q[:,0]>=xlo)&(q[:,0]<=xhi)&(q[:,1]>=ylo)&(q[:,1]<=yhi)&
             (q[:,2]>=zlo)&(q[:,2]<=zhi)]

stats={}
for label, data in [('02',scan),('01',comparison),('03',local)]:
    grip = crop(data,-42,50,-66,19,-5,110)
    # Sequential check includes the reference pose and a 18 mm insertion.
    sweep = min(gate_distance(grip,a).min() for a in np.radians(np.arange(101)))
    entry = min(gate_distance(grip-[0,0,k],np.radians(100)).min() for k in np.arange(0,18.1,.5))
    fixed = min(box_distance(grip-[0,0,k],lo,hi).min()
                for k in np.arange(0,18.1,.5) for _,lo,hi in checks[:-1])
    closed = gate_distance(grip,0).min()
    stats[label] = {'sweep':round(float(sweep),2),'entry':round(float(entry),2),
                    'frame':round(float(fixed),2),'closed':round(float(closed),2)}
print('gate and frame',stats)
print('pad z',pad_top)
# Include all vertices of both heel scans, no subsampling.
def closest_cylinder(data,z,Z,r):
    candidates=data[data[:,2]>108]
    d=cylinder_distance(candidates,-26,z,Z,r)
    return float(d.min())
clearance={
    'shaft':min(closest_cylinder(a,161,238,16) for a in base_scans),
    'socket':min(closest_cylinder(a,136,180,18) for a in base_scans)
}
print('pole envelope',clearance)
hull_slack = min(float(c+2-(heel @ n).max()) for n,c in zip(normals,constants))
print('heel plan minimum slack',hull_slack)
assert min(s['sweep'] for s in stats.values())>0
assert min(s['entry'] for s in stats.values())>0
assert min(s['frame'] for s in stats.values())>0
assert min(clearance.values())>0

# Render a coarse triangle mesh from the original cleaned connectivity and
# the oriented vertices in exactly the same order.
cell = np.floor((scan-scan.min(0))/2.25).astype(np.int64)
key=(cell[:,0]*256+cell[:,1])*256+cell[:,2]
_,inverse = np.unique(key,return_inverse=True)
count=np.bincount(inverse)
vertices=np.column_stack([np.bincount(inverse,weights=v)/count for v in scan.T])
ply = out / 'Karcher-02-cleaned.ply'
with ply.open('rb') as f:
    while (line:=f.readline()).strip()!=b'end_header':
        if line.startswith(b'element vertex'): assert int(line.split()[-1])==len(scan)
    offset=f.tell()+24*len(scan)
raw=np.memmap(ply, mode='r',offset=offset,dtype=[('n','u1'),('face','<i4',(3,))])
assert np.all(raw['n']==3)
indices=inverse[raw['face']]
nondeg=(indices[:,0]!=indices[:,1])&(indices[:,1]!=indices[:,2])&(indices[:,0]!=indices[:,2])
indices=indices[nondeg]
_,keys=np.unique(np.sort(indices,axis=1),axis=0,return_index=True)
indices=indices[keys]
payload=dict(mesh=vertices.round(2).tolist(),index=indices.tolist(),
             parts=[[round(float(v),2) for v in t[:9]]+t[9:] for t in faces],
             checks=stats,clearance={k:round(v,2) for k,v in clearance.items()})
print('mesh',len(vertices),len(indices),'assembly',len(faces))
template=(work/'oem_assembly_view.html').read_text()
(out/'Karcher-WV50-cradle-3D.html').write_text(template.replace('ASSEMBLY_DATA',json.dumps(payload,separators=(',',':'))))
