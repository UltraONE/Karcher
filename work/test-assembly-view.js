const vm=require('vm'), fs=require('fs');
const ctx=new Proxy({}, {get:(_,key)=>key in {fills:1}?0:()=>{}});
const controls=[-20,0,20].map(angle=>({dataset:{angle},setAttribute(){}}));
const scan={setAttribute(){}}, reset={};
const canvas={clientWidth:1000,clientHeight:700,getContext:()=>ctx,setPointerCapture(){},addEventListener(){}};
const doc={querySelector:x=>({"canvas":canvas,"#scan":scan,"#reset":reset}[x]),querySelectorAll:()=>controls};
vm.runInNewContext(fs.readFileSync("work/assembly-inline.js","utf8"),{
 document:doc,devicePixelRatio:1,requestAnimationFrame:f=>f(),addEventListener(){},Math
});
controls[0].onclick();controls[2].onclick();scan.onclick({currentTarget:scan});reset.onclick();
canvas.onpointerdown({clientX:10,clientY:10,pointerId:1});canvas.onpointermove({clientX:25,clientY:25});canvas.onpointerup();
console.log("Initialization and angle, visibility and orbit handlers completed.");
