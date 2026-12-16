import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

q=np.load('work/oriented.npy')
section=q[(abs(q[:,2]-48)<.65)&(q[:,1]<-8),:2]
lo=section.min(0); hi=section.max(0); center=(lo+hi)/2
N=72
angles=np.arange(N)*2*np.pi/N
direction=np.column_stack((np.cos(angles),np.sin(angles)))
def radii(z):
 points=q[(abs(q[:,2]-z)<.65)&(q[:,1]<-8),:2]-center
 theta=np.arctan2(points[:,1],points[:,0])
 r=np.linalg.norm(points,axis=1)
 samples=[]
 for angle in angles:
  delta=np.angle(np.exp(1j*(theta-angle)))
  samples.append(np.median(r[np.abs(delta)<np.deg2rad(5)]))
 samples=np.array(samples)
 good=np.isfinite(samples)
 assert good.sum()>65
 samples=np.interp(angles,angles[good],samples[good],period=2*np.pi)
 return .2*np.roll(samples,1)+.6*samples+.2*np.roll(samples,-1)

levels=[0,1,6,11,12]
profiles=[radii(42+z)+.35+(.45 if z in [0,12] else 0) for z in levels]
required=np.max(profiles,axis=0)+3.4
# Use a symmetric outer ellipse that clears the scan-derived bore at every angle.
semi_axes=np.array([22.0,18.0])
ellipse=1/np.sqrt(np.sum((direction/semi_axes)**2,axis=1))
outer=ellipse*max(1.0,float(np.max(required/ellipse)))
assert np.min(outer-np.max(profiles,axis=0))>=3.39

def half(start,offset):
 idx=np.arange(start,start+N//2+1)%N
 rings=[];faces=[]
 for z,r in zip(levels,profiles):
  for radius in (r,outer):
   for x,y in direction[idx]*radius[idx,None]:
    rings.append((x+offset,y,z))
 m=len(idx)
 def v(k,j,i):return k*2*m+j*m+i
 def quad(a,b,c,d):faces.extend(((a,b,c),(a,c,d)))
 for i in range(m-1):
  quad(v(0,0,i),v(0,0,i+1),v(0,1,i+1),v(0,1,i))
  t=len(levels)-1
  quad(v(t,0,i),v(t,1,i),v(t,1,i+1),v(t,0,i+1))
  for k in range(t):
   quad(v(k,0,i),v(k+1,0,i),v(k+1,0,i+1),v(k,0,i+1))
   quad(v(k,1,i),v(k,1,i+1),v(k+1,1,i+1),v(k+1,1,i))
 for k in range(len(levels)-1):
  quad(v(k,0,0),v(k,1,0),v(k+1,1,0),v(k+1,0,0))
  i=m-1
  quad(v(k,0,i),v(k+1,0,i),v(k+1,1,i),v(k,1,i))
 xyz=np.array(rings); f=np.array(faces)
 tri=xyz[f]
 vol=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6
 if vol<0:f=f[:,::-1]
 edges=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
 assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2)
 return xyz[f]

t=np.concatenate([half(0,0),half(36,51)])
with open('outputs/Karcher-WV50-fit-test.stl','wb') as f:
 f.write(b'Karcher WV50 12 mm fit test - two shells'.ljust(80,b'\0'))
 f.write(struct.pack('<I',len(t)))
 for a,b,c in t:
  norm=np.cross(b-a,c-a); norm/=np.linalg.norm(norm)
  f.write(struct.pack('<12fH',*norm,*a,*b,*c,0))
print('Raw scan section',np.round(hi-lo,2),'triangles',len(t),'print bounds',np.round(np.ptp(t.reshape(-1,3),axis=0),2))

W,H=1560,1040
im=Image.new('RGB',(W,H),'#eff3f7');d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
bold='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def label(x,y,s,size=25,b=False,fill='#1d354c'):
 d.text((x,y),s,font=ImageFont.truetype(bold if b else font,size),fill=fill)
def line(pts,color='#1f6d88',width=4):d.line(pts,fill=color,width=width,joint='curve')
d.rounded_rectangle((45,135,760,970),radius=27,fill='white')
d.rounded_rectangle((785,135,1515,970),radius=27,fill='white')
label(54,29,'Kärcher WV 50 на штанге',52,True)
label(57,93,'Схема крепления и посадочная проба',25)
label(75,161,'Вид сбоку',30,True)
photo=Image.open('work/photos/IMG_3177-dec.jpg')
photo=photo.crop((117,24,311,517))
photo=ImageOps.contain(photo,(330,680))
im.paste(photo,(103,218))
# User photo crop: left shell, right outer handle; mark the lower half of the grip.
d.rounded_rectangle((304,615,469,659),radius=14,fill='#2cbed1',outline='#12516f',width=4)
line([(470,637),(547,665),(601,755)],'#22546c',17)
d.rounded_rectangle((576,731,634,823),radius=12,fill='#2cbed1',outline='#12516f',width=4)
line([(605,819),(605,913)],'#22546c',21)
d.rounded_rectangle((595,778,613,798),radius=5,fill='#eff3f7')
line([(424,614),(501,595),(708,595)])
label(497,534,'Хомут под',24,True)
label(497,559,'кнопкой',24,True)
label(420,686,'Кронштейн',23,True)
label(465,743,'Гнездо',22,True)
label(441,773,'с окном',22)
label(641,859,'Штанга',22)
label(78,931,'Угол кронштейна уточняется после примерки',22)
label(825,161,'Сечение хомута',30,True)
label(827,208,'Профиль из PLY, вид поперёк рукоятки',23)
cx,cy,k=1153,480,10
def xy(x,y):return (cx+x*k,cy-y*k)
def poly(rad,ids):return [xy(*p) for p in direction[ids]*rad[ids,None]]
mid=profiles[2]
for j,color in [(0,'#2cbed1'),(36,'#51a0cb')]:
 ids=np.arange(j,j+37)%72
 d.polygon(poly(outer,ids)+poly(mid,ids)[::-1],fill=color,outline='#12516f',width=3)
for a in [cx-245,cx+215]:
 d.rounded_rectangle((a,cy-25,a+30,cy+25),radius=5,fill='#9aadc0',outline='#24516b',width=2)
 line([(a+15,cy-43),(a+15,cy+43)],'#2f4357',5)
label(1047,456,'Рукоятка',34,True)
label(1056,497,'≈36 × 28 мм',27)
label(853,715,'Рабочий хомут стягивается двумя винтами.',24)
label(853,758,'В STL — две половинки высотой 12 мм.',24,True)
label(853,798,'Для примерки соедини их резинкой.',24)
label(853,879,'Гнездо и кронштейн показаны на схеме.',22)
label(853,913,'STL содержит только пробу хомута.',22)
im.save('outputs/Karcher-WV50-mount-concept.png')
