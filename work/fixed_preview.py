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
# Fixed offset bracket. The lower restraint is a belt around the casing.
tube(0,-77,-109,55,19,5,'#328780',0,True)
tube(0,-77,-200,101,13.5,2,'#293c4c')
box(-12,-77,-56,24,31,37,'#355977')
mesh=np.load('work/oriented.npy')
vac=mesh[(abs(mesh[:,2]+6)<2),:2]
low,high=np.quantile(vac,[.005,.995],axis=0)
center=(low+high)/2
r=(high-low)/2
for i in range(64):
 a0,a1=np.arange(i,i+2)*math.tau/64
 xy=lambda a,e: (center[0]+(r[0]+e)*math.cos(a),center[1]+(r[1]+e)*math.sin(a))
 v=[(*xy(a,e),z) for e in [0,1.7] for z in [-13,1] for a in [a0,a1]]
 add(v,[(2,3,6),(3,7,6),(4,5,6),(5,7,6),(0,4,1),(1,4,5)],'#236b72')
q=np.load('work/oriented.npy')
points=q[np.random.default_rng(33).choice(len(q),29000,replace=False)].round(1).tolist()
p=Path('work/assembly-view-template.html').read_text()
import re
p=re.sub(r'  <button data-angle=.*?</button>\n','',p)
p=p.replace('Положения кронштейна','Управление просмотром').replace('Кронштейн и нижняя опора','Неподвижный кронштейн и нижняя лента')
Path('outputs/Karcher-WV50-fixed-layout.html').write_text(p.replace('FACES_DATA',json.dumps(faces,separators=(',',':'))).replace('POINTS_DATA',json.dumps(points,separators=(',',':'))))
