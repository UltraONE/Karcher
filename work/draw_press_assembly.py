from pathlib import Path
import json
import numpy as np

root=Path(__file__).resolve().parents[1]
work=root/'work'
out=root/'outputs'
old=(out/'Karcher-WV50-cradle-3D.html').read_text()
data=json.loads(old.split('const data=',1)[1].split(';\n',1)[0])
data['parts']=[t for t in data['parts'] if min(t[2:9:3])>=117 and
               not (t[9]=='#236b80' and max(t[1:8:3])<=-48)]
parts=data['parts']
blue='#236b80'
orange='#df6a24'
brass='#984c21'
dark='#33464d'
fixed=[]
slider=[]
shoe=[]
def box(lo,hi,color,move=0,check=None):
    x,y,z=lo
    X,Y,Z=hi
    v=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    sides=((0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),
           (1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7))
    parts.extend([*(d for i in side for d in v[i]),color,move] for side in sides)
    if check is not None:
        check.append((np.array(lo),np.array(hi)))

# Rear spine turns into a single side arm. The arm ends outside the body.
box((-11,-54,84),(11,-47,136),blue,check=fixed)
box((8,-54,84),(44,-46,95),blue,check=fixed)
box((35,-49,84),(44,-4,96),blue,check=fixed)
# Three sides of a guide, with an open passage for the removable tongue.
box((35,-7,84),(44,.8,96),blue,check=fixed)
box((35,7.2,84),(44,13,96),blue,check=fixed)
box((35,.8,93),(44,7.2,96),blue,check=fixed)
box((35,.8,83),(44,7.2,86),blue,check=fixed)
# Removable tongue slides in from the outside, with a keyed stop at the guide.
box((-2,1,86),(46,7,93),orange,1,slider)
box((44,-1,84),(49,9,95),orange,1,slider)
# Travel of the screw and its swivel pad is independent of insertion.
box((1.5,2.5,72),(4.5,5.5,98),dark,2,shoe)
box((-.5,1.5,97),(6.5,6.5,101),brass,2,shoe)
box((-.5,1.2,68),(6.5,6.8,72),dark,2,shoe)
# Retaining crosspin on the outer side. Installs after insertion.
for y,Y in [(-7,-3), (10,14)]:
    box((43,y,84),(54,Y,88),blue,check=fixed)
    box((43,y,91),(54,Y,95),blue,check=fixed)
    box((43,y,88),(49,Y,91),blue,check=fixed)
    box((52,y,88),(54,Y,91),blue,check=fixed)
box((49.4,-9,88.2),(51.8,16,90.8),dark,3)

def distance(points, bounds):
    lo,hi=bounds
    d=np.maximum(lo-points,points-hi)
    return np.linalg.norm(d.clip(0),axis=1)+np.minimum(d.max(1),0)

data['press']={}
for label,name,shift in [('02','oriented',0),('01','oriented01',0),('03','oriented03',19)]:
    q=np.load(work/(name+'.npy'))
    q[:,2]+=shift
    fixture=q[(q[:,0]>-18)&(q[:,1]<24)&(q[:,2]>72)]
    passage=q[(q[:,0]>-14)&(q[:,1]>-13)&(q[:,1]<24)&(q[:,2]>66)&(q[:,2]<122)]
    frame=min(distance(fixture-[0,0,lift],b).min()
              for lift in np.arange(0,18.1,.5) for b in fixed)
    insertion=min(distance(passage-[dx,0,0],b).min()
                  for dx in np.arange(0,48.1,.5) for b in slider+shoe)
    contact=passage[(passage[:,0]>=-.5)&(passage[:,0]<=6.5)&
                    (passage[:,1]>=1.5)&(passage[:,1]<=6.5)&(passage[:,2]>101),2].min()
    # The lower pad first touches the scan at the end of the screw stroke.
    before=contact-101
    assert frame>0 and insertion>0 and before>0, (label,frame,insertion,before)
    data['press'][label]=dict(frame=round(float(frame),2),insertion=round(float(insertion),2),
                              stroke=round(float(before),2))
print(data['press'])
template=(work/'oem_assembly_view.html').read_text()
template=template.replace('чашка и откидная скоба','чашка и винтовой прижим')
template=template.replace('чашка и откидная скоба','чашка и винтовой прижим')
template=template.replace('ложемент, скоба и габарит штанги','ложемент, жёсткий язычок и винтовой прижим')
template=template.replace('<button data-step="2">Скоба закрыта</button>','<button data-step="2">Язычок вставлен</button><button data-step="3">Прижим опущен</button>')
template=template.replace('max="2" step=".01" value="2"','max="3" step=".01" value="3"')
template=template.replace('Откидная скоба','Съёмный жёсткий язычок')
template=template.replace('Геометрия замка скобы и посадки на наконечник ещё не определена. Втулка и штанга показаны как габариты.',
    'Прижим упирается в нижнюю перемычку рукоятки изнутри проёма. Поперечный штифт удерживает язычок в направляющей. Посадка втулки на наконечник пока показана габаритом.')
template=template.replace("const door=batch(parts.filter((_,i)=>data.parts[i][10]===1));",
    """const tongue=batch(parts.filter((_,i)=>data.parts[i][10]===1));
const shoe=batch(parts.filter((_,i)=>data.parts[i][10]===2));
const pin=batch(parts.filter((_,i)=>data.parts[i][10]===3));""")
template=template.replace('progress=2','progress=3')
a=template.index(' const theta=')
b=template.index('\n}',a)
template=template[:a]+''' const slide=48*Math.max(0,Math.min(1,2-progress));
 const lift=18*Math.max(0,1-progress);
 const press=data.press['02'].stroke*Math.max(0,progress-2);
 if(show)render(body,[0,0,-lift],0);
 render(fixed,[0,0,0],0);
 render(tongue,[slide,0,0],0);
 render(shoe,[slide,0,press],0);
 if(progress>=2)render(pin,[0,0,0],0);'''+template[b:]
a=template.index(' status.textContent=value===0')
b=template.index('\n steps.',a)
template=template[:a]+""" status.textContent=value===0?'Прибор над чашкой':value<1?'Пятка опускается в чашку':value===1?'Пятка в чашке':value<2?'Язычок входит сбоку':value===2?'Язычок вставлен':value<3?'Башмак опускается':'Башмак касается перемычки';"""+template[b:]
template=template.replace("update(seconds<1.2?seconds/1.2:seconds<1.85?1:Math.min(2,1+(seconds-1.85)/1.35));","update(Math.min(3,seconds/1.35));")
template=template.replace('if(progress<2)','if(progress<3)')
a=template.index('const gate=Math.min')
template=template[:a]+"""const entry=Math.min(...Object.values(data.press).map(x=>x.insertion));
const frame=Math.min(...Object.values(data.press).map(x=>x.frame));
document.querySelector('#results').textContent=
 'Зазоры по сканам: при посадке до стойки '+mm.format(frame)+' мм, при вводе язычка '+mm.format(entry)+' мм, до габарита втулки '+mm.format(data.clearance.socket)+' мм. Контакт башмака показан по скану 02, сжатие накладки не смоделировано.';
addEventListener('resize',requestDraw);update(3);
</script>
"""
(out/'Karcher-WV50-draw-press.html').write_text(template.replace('ASSEMBLY_DATA',json.dumps(data,separators=(',',':'))))
