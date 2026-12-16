
function loads({mass, force, gFactor, lever, gravityLever, offset, spacing, width, depth, mu, radius}) {
  const weight = mass * 9.81 * gFactor;
  const bending = force * lever / 1000 + weight * gravityLever / 1000;
  const twist = force * offset / 1000;
  return {
    totalForce: force + weight,
    bending,
    twist,
    contactForce: bending * 1000 / spacing,
    frictionNormal: twist * 1000 / (mu * radius),
    bendingStress: 6 * bending * 1000 / (width * depth ** 2)
  };
}


const fields = [
 ["mass","Масса прибора с водой, кг",.8,.01],
 ["force","Сила у стекла, Н",20,1],
 ["gFactor","Множитель нагрузки от массы",1,.1],
 ["lever","Плечо силы от стекла, мм",160,1],
 ["gravityLever","Плечо центра масс, мм",80,1],
 ["offset","Боковое смещение контакта, мм",70,1],
 ["spacing","Расстояние между опорами, мм",45,1],
 ["width","Ширина сечения кронштейна, мм",24,1],
 ["depth","Толщина сечения по изгибу, мм",12,1],
 ["mu","Принятый коэффициент трения",.2,.01],
 ["radius","Эффективный радиус трения, мм",15,1]
];
const results = [
 ["totalForce","Сила в соединении, Н"],["bending","Изгибающий момент, Н·м"],
 ["twist","Крутящий момент, Н·м"],["contactForce","Сила в каждой из пары опор, Н"],
 ["frictionNormal","Требуемый зажим при удержании кручения трением, Н"],
 ["bendingStress","Номинальное напряжение изгиба, МПа"]
];
const inputs = Object.fromEntries(fields.map(([key,label,value,step])=>{
 const wrap=document.createElement("label");wrap.textContent=label;
 const input=document.createElement("input");input.type="number";input.step=step;input.min=0;input.value=value;
 wrap.append(input);document.querySelector("#inputs").append(wrap);input.addEventListener("input",render);
 return [key,input];
}));
const outputs = Object.fromEntries(results.map(([key,label])=>{
 const wrap=document.createElement("label");wrap.textContent=label;
 const output=document.createElement("output");wrap.append(output);document.querySelector("#results").append(wrap);
 return [key,output];
}));
for(const [name,force,gFactor,offset] of [["Лёгкий проход",10,1,30],["Уверенный прижим",20,1,70],["Рывок и нагрузка с края",40,3,140]]){
 const button=document.createElement("button");button.textContent=name;
 button.onclick=()=>{for(const [key,value] of Object.entries({force,gFactor,offset}))inputs[key].value=value;render()};
 document.querySelector("#cases").append(button,document.createTextNode(" "));
}
function render(){
 const values=Object.fromEntries(Object.entries(inputs).map(([key,input])=>[key,input.valueAsNumber]));
 const valid=Object.values(values).every(x=>Number.isFinite(x)&&x>=0)
  && ["spacing","width","depth","mu","radius"].every(key=>values[key]>0);
 const computed=valid?loads(values):{};
 for(const [key,out] of Object.entries(outputs)){
  out.value=valid?computed[key].toLocaleString("ru",{maximumFractionDigits:2}):"—";
 }
 document.querySelector("#invalid").textContent=valid?"":"Введи неотрицательные значения. Размеры сечения, радиус, трение и расстояние между опорами должны быть больше нуля.";
}
render();
