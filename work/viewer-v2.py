import struct,json
from pathlib import Path
p=Path('outputs/Karcher-WV50-fit-v2.stl').read_bytes()
n=struct.unpack_from('<I',p,80)[0]
assert len(p)==84+50*n
tri=[list(x[3:12]) for x in struct.iter_unpack('<12fH',p[84:])]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Посадочная проба WV 50</title>
<style>*{box-sizing:border-box}body{margin:0;background:#eef3f7;color:#162d40;font:16px system-ui}header{padding:24px 30px;background:white;display:flex;justify-content:space-between;align-items:center;gap:14px}h1{margin:0 0 4px;font-size:24px}p{margin:0;color:#435b6c}button{font:inherit;background:#e0eef3;border:1px solid #9ab6c3;border-radius:8px;padding:8px 15px;color:inherit;cursor:pointer}canvas{display:block;width:100%;height:calc(100dvh - 100px);touch-action:none;cursor:grab}canvas:active{cursor:grabbing}</style>
<header><div><h1>Посадочная проба WV 50</h1><p>Перетаскивание — поворот · Колесо — масштаб</p></div><div><button id="join">Собрать</button> <button id="reset">Сбросить вид</button></div></header><canvas aria-label="Трёхмерный просмотр двух половинок хомута"></canvas>
<script>
const triangles=DATA, canvas=document.querySelector("canvas"), ctx=canvas.getContext("2d");
let rx, ry, zoom, pointer, assembled=false;
const cx=25.5, cz=6;
function reset(){rx=.55;ry=-.38;zoom=1;draw()}
function draw(){
 const w=canvas.clientWidth,h=canvas.clientHeight,dpr=devicePixelRatio||1;
 canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.scale(dpr,dpr);
 const s=Math.min(w/130,h/85)*zoom,a=Math.cos(rx),b=Math.sin(rx),c=Math.cos(ry),d=Math.sin(ry);
 const faces=triangles.map((t,i)=>{
 const p=[];for(let j=0;j<9;j+=3){
 const offset=assembled?(i>=triangles.length/2?51:0):cx;
 const x=t[j]-offset,y=t[j+1],z=t[j+2]-cz,hx=c*x+d*z,hz=c*z-d*x;
 p.push([hx,a*y-b*hz,b*y+a*hz]);
 }
 const u=p[1].map((v,j)=>v-p[0][j]),v=p[2].map((v,j)=>v-p[0][j]);
 const normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
 return {p,normal,z:p.reduce((sum,v)=>sum+v[2],0),other:i>=triangles.length/2};
 }).filter(f=>f.normal[2]>0).sort((l,r)=>l.z-r.z);
 for(const {p,normal,other} of faces){
 const light=.64+.36*Math.max(0,(-.3*normal[0]+.35*normal[1]+.88*normal[2])/Math.hypot(...normal));
 const rgb=(other?[62,137,185]:[44,168,178]).map(n=>Math.round(n*light));
 const color='rgb('+rgb.join(',')+')';
 ctx.beginPath();p.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](w/2+s*x,h/2-s*y));ctx.closePath();
 ctx.fillStyle=color;ctx.fill();ctx.strokeStyle=color;ctx.lineWidth=.65;ctx.stroke();
 }
}
canvas.onpointerdown=e=>{pointer=e;canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(!pointer)return;ry+=(e.clientX-pointer.clientX)*.012;rx+=(e.clientY-pointer.clientY)*.012;pointer=e;draw()};
canvas.onpointerup=canvas.onpointercancel=()=>{pointer=null};
canvas.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.max(.35,Math.min(5,zoom*Math.exp(-e.deltaY*.001)));draw()},{passive:false});
document.querySelector('#reset').onclick=reset;document.querySelector('#join').onclick=e=>{assembled=!assembled;e.currentTarget.textContent=assembled?'Разнести половинки':'Собрать';draw()};addEventListener('resize',draw);reset();
</script>'''
Path('outputs/Karcher-WV50-fit-v2-view.html').write_text(html.replace('DATA',json.dumps(tri,separators=(',',':'))))
print(n, 'triangles, valid binary STL and standalone HTML')
