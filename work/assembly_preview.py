from pathlib import Path
import numpy as np
import struct, json, math
faces=[]
def add(v,i,c,m=0):
 for ids in i:faces.append([*[round(x,2) for j in ids for x in v[j]],c,m])
def box(x,y,z,a,b,d,c,m=0):
 v=[(x+i*a,y+j*b,z+k*d) for k in [0,1] for j in [0,1] for i in [0,1]]
 add(v,[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)],c,m)
def tube(cx,cy,z,h,r,wall,c,m=0,slot=False):
 n=40
 for i in range(n):
  a,b=(math.tau*j/n for j in (i,i+1))
  cuts=[0,h] if not slot else [0,14,29,h]
  for l,u in zip(cuts,cuts[1:]):
   if slot and l==14 and abs(math.remainder((a+b)/2+math.pi/2,math.tau))<.23: continue
   v=[(cx+R*math.cos(t),cy+R*math.sin(t),z+w) for R in [r,r-wall] for w in [l,u] for t in [a,b]]
   add(v,[(0,1,2),(1,3,2),(4,6,5),(5,6,7),(0,4,1),(1,4,5),(2,3,6),(3,7,6)],c,m)
def disk(x,y,z,r,c):
 n=48
 v=[(x,y,z)]+[(x,y+r*math.cos(math.tau*i/n),z+r*math.sin(math.tau*i/n)) for i in range(n)]
 add(v,[(0,1+i,1+(i+1)%n) for i in range(n)],c)
raw=Path('outputs/Karcher-WV50-fit-v5.stl').read_bytes()
for i,t in enumerate(struct.iter_unpack('<12fH',raw[84:])):
 v=np.array(t[3:12]).reshape(3,3)+[-3-(51 if i>=1456 else 0),-27,37.5]
 add(v,[(0,1,2)],'#263847')
for x in [-31,17]:
 for y in [-30,-26]:box(x,y,37.5,8,3,12,'#263847')
box(-12,-53,-20,24,12,69,'#355977')
box(-12,-53,37.5,24,9,12,'#355977')
box(-15,-54,-6,30,14,12,'#355977')
box(-12,-41,-5,24,1,10,'#30a49a')
for x in [-18,18]:
 disk(x,-63,-21,30.5,'#355977')
 for angle in [-20,0,20]:
  q=math.radians(angle)
  disk(x+(.1 if x>0 else -.1),-63+26*math.sin(q),-21-26*math.cos(q),2.15,'#d4e5ee')
 disk(x+(.1 if x>0 else -.1),-63,-21,3,'#e6edf1')
box(-11,-70.5,-59,22,15,39,'#328780',1)
tube(0,-63,-111,56,19,5,'#328780',1,True)
tube(0,-63,-202,101,13.5,2,'#293c4c',1)
q=np.load('work/oriented.npy')
points=q[np.random.default_rng(33).choice(len(q),29000,replace=False)].round(1).tolist()
p=Path('work/assembly-view-template.html').read_text()
Path('outputs/Karcher-WV50-assembly.html').write_text(p.replace('FACES_DATA',json.dumps(faces,separators=(',',':'))).replace('POINTS_DATA',json.dumps(points,separators=(',',':'))))
