from pathlib import Path
p=Path('work/assembly_preview.py')
s=p.read_text()
a=s.index('for x in [-18,18]:')
b=s.index('q=np.load',a)
s=s[:a]+'''# Fixed offset bracket. The lower restraint is a belt around the casing.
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
''' +s[b:]
s=s.replace('outputs/Karcher-WV50-assembly.html','outputs/Karcher-WV50-fixed-layout.html')
s=s.replace("p=Path('work/assembly-view-template.html').read_text()",'''p=Path('work/assembly-view-template.html').read_text()
import re
p=re.sub(r'  <button data-angle=.*?</button>\\n','',p)
p=p.replace('Положения кронштейна','Управление просмотром').replace('Кронштейн и нижняя опора','Неподвижный кронштейн и нижняя лента')''')
Path('work/fixed_preview.py').write_text(s)
