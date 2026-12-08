import {example,solve} from './engine.mjs';
import {initLessonPlayer} from './player.mjs';
const $=id=>document.getElementById(id);
const stored=key=>{try{return localStorage.getItem('cts04-'+key)}catch{return null}};
function save(key,value){try{localStorage.setItem('cts04-'+key,value)}catch{}}
let language=(new URLSearchParams(location.search).get('lang')||stored('language'))==='en'?'en':'zh';
const tr=(zh,en)=>language==='en'?en:zh;
let preset='regular',model=example(),result=solve(model),selected='D',step=model.depth+1;
const fields=['x','y','sx','sy','delay'];
const sink=()=>model.sinks.find(s=>s.id===selected);
const fmt=value=>Number(value.toPrecision(10)).toString();
const xp=x=>28+x*35,yp=y=>272-y*30;
function plot(svg,r,c,stage,selectedId){
 const route=r.paths.find(p=>p.id===selectedId).route;
 const active=new Set(route.slice(1));
 let markup='<rect x="28" y="32" width="420" height="240" fill="#102d36" stroke="#36565e"/>';
 for(let x=1;x<12;x++)markup+='<path d="M '+xp(x)+' 32 v 240" stroke="#24434b"/>';
 for(let y=1;y<8;y++)markup+='<path d="M 28 '+yp(y)+' h 420" stroke="#24434b"/>';
 function edge(e,color,width){
  const a=r.nodes[e.from],b=r.nodes[e.to],dash=e.stage>c.depth?' stroke-dasharray="4 3"':'';
  return '<line x1="'+xp(a.x)+'" y1="'+yp(a.y)+'" x2="'+xp(b.x)+'" y2="'+yp(b.y)+'" stroke="'+color+'" stroke-width="'+width+'"'+dash+'/>';
 }
 const shown=r.edges.filter(e=>e.stage<=stage);
 markup+=shown.map(e=>edge(e,'#73cbb7',2)).join('');
 markup+=shown.filter(e=>active.has(e.to)).map(e=>edge(e,'#e6bf73',4)).join('');
 for(const s of c.sinks){
  const x=xp(s.x),y=yp(s.y);
  markup+='<g data-sink="'+s.id+'"><circle cx="'+x+'" cy="'+y+'" r="10" fill="transparent"/><circle cx="'+x+'" cy="'+y+'" r="4.5" fill="'+(s.id===selectedId?'#e5bd78':'#e8e5d8')+'"/><text x="'+(x+6)+'" y="'+(y-8)+'">'+s.id+'</text></g>';
 }
 const [sx,sy]=c.source,x=xp(sx),y=yp(sy);
 svg.innerHTML=markup+'<path d="M '+x+' '+(y-5)+' l 5 5 -5 5 -5 -5 z" fill="#e6bf73"/><text x="'+(x+6)+'" y="'+(y+17)+'">CLK</text>';
}
function syncFields(){
 const s=sink();
 for(const [id,value] of Object.entries({x:s.x,y:s.y,sx:model.source[0],sy:model.source[1],delay:model.delay})){
  $(id).value=String(value);$(id).removeAttribute('aria-invalid');
 }
 $('depth').value=model.depth;$('sink').value=selected;
}
function validate(){
 let valid=true;
 for(const id of fields){
  const a=$(id),v=a.valueAsNumber,limit=id.endsWith('x')?12:8;
  const ok=Number.isFinite(v)&&v>=0&&(id==='delay'||v<=limit);
  a.setAttribute('aria-invalid',String(!ok));if(!ok)valid=false;
 }
 if(valid){
  try{solve(readForm())}catch{
   $('delay').setAttribute('aria-invalid','true');
   $('diagnostic').textContent=tr('此延迟与当前几何组合超出数值范围。图中保留上一次有效输入。','This delay and geometry exceed the numeric range. The diagram keeps the last valid inputs.');
   return false;
  }
 }
 $('diagnostic').textContent=valid?'':tr('请输入有效数值：x 在 0–12，y 在 0–8，线延迟 ≥ 0。图中保留上一次有效输入。','Enter valid values: x from 0 to 12, y from 0 to 8, and delay ≥ 0. The diagram keeps the last valid inputs.');
 return valid;
}
function render(){
 result=solve(model);
 plot($('diagram'),result,model,step,selected);
 $('diagram').setAttribute('aria-label',tr('时钟树，追踪端点 ','Clock tree tracing sink ')+selected);
 $('legend').textContent=tr('菱形为 CLK，圆点为端点。金线追踪所选路径，虚线为末端接入。','Diamond: CLK. Dots: sinks. Gold traces the selected path. Dashed lines are attachments.');
 $('step').textContent=step===0?tr('公共引线：从 CLK 先水平、再垂直到根。','Shared lead: travel horizontally then vertically from CLK to the root.'):step<=model.depth?tr('骨架第 '+step+' 层：在每个父矩形内延伸 H 形分支。','Backbone level '+step+': extend H branches inside each parent rectangle.'):tr('完整树：叶中心以先横后竖的接入线连接端点。','Complete tree: horizontal then vertical attachments connect leaves to sinks.');
 $('prev').disabled=step===0;$('next').disabled=step===model.depth+1;
 const route=result.paths.find(p=>p.id===selected).route.slice(1);
 const traced=route.map(id=>result.edges[id-1]).filter(e=>e.stage<=step);
 const lengths=traced.map(e=>e.length);
 $('path').textContent=tr('当前已绘路径 → ','Visible path toward ')+selected+' : '+lengths.map(fmt).join(' + ')+' = '+fmt(lengths.reduce((a,b)=>a+b,0));
 $('rows').innerHTML=result.paths.map(p=>'<tr><td>'+p.id+'</td><td>'+fmt(p.length)+'</td><td>'+fmt(p.arrival)+'</td></tr>').join('');
 $('skew').textContent=tr('偏斜','Skew')+' = '+fmt(result.max)+' − '+fmt(result.min)+' = '+fmt(result.skew);
}
function load(name){
 preset=name;model=example(name);selected='D';step=model.depth+1;$('preset').value=name;
 $('sink').replaceChildren(...model.sinks.map(s=>new Option(s.id,s.id)));syncFields();validate();render();
}
$('preset').onchange=e=>load(e.target.value);
$('reset').onclick=()=>load(preset);
$('tryOffset').onclick=()=>{load('offset');location.hash='lab';$('sink').focus()};
$('sink').onchange=e=>{selected=e.target.value;syncFields();validate();render()};
function readForm(){
 const candidate=structuredClone(model);
 Object.assign(candidate.sinks.find(s=>s.id===selected),{x:$('x').valueAsNumber,y:$('y').valueAsNumber});
 candidate.source=[$('sx').valueAsNumber,$('sy').valueAsNumber];candidate.delay=$('delay').valueAsNumber;
 candidate.depth=Number($('depth').value);
 return candidate;
}
function commitForm(){
 if(!validate())return;
 const candidate=readForm();
 if(candidate.depth!==model.depth)step=candidate.depth+1;
 model=candidate;render();
}
$('depth').onchange=commitForm;
for(const id of fields)$(id).addEventListener('input',commitForm);
$('prev').onclick=()=>{if(step>0)step--;render();if($('prev').disabled)$('next').focus()};
$('next').onclick=()=>{if(step<model.depth+1)step++;render();if($('next').disabled)$('prev').focus()};
const diagram=$('diagram');let drag=null;
const local=e=>new DOMPoint(e.clientX,e.clientY).matrixTransform(diagram.getScreenCTM().inverse());
diagram.addEventListener('pointerdown',e=>{
 const hit=e.target.closest('[data-sink]');if(!hit)return;
 selected=hit.dataset.sink;drag={start:local(e),x:sink().x,y:sink().y,id:e.pointerId};diagram.setPointerCapture(e.pointerId);
 syncFields();validate();render();e.preventDefault();
});
diagram.addEventListener('pointermove',e=>{
 if(!drag||drag.id!==e.pointerId)return;
 const point=local(e),dx=Math.round((point.x-drag.start.x)/3.5)/10,dy=Math.round((drag.start.y-point.y)/3)/10;
 $('x').value=Math.max(0,Math.min(12,drag.x+dx));$('y').value=Math.max(0,Math.min(8,drag.y+dy));
 commitForm();
});
diagram.addEventListener('lostpointercapture',()=>{drag=null});
const regular=solve(example()),recursive=solve(example('recursive')),offset=solve(example('offset')),lead=solve(example('lead'));
const questions=[
 ['宽 12、高 8 的根到右侧分叉点，水平线长多少？','How long is the horizontal leg from the root to the right fork on a 12 × 8 chip?',3,'宽度四等分，12 ÷ 4 = 3。','The fork lies one quarter-width away: 12 / 4 = 3.'],
 ['第一层规则叶中心离根多远？','How far is a regular first-level leaf from the root?',regular.paths[0].length,'先横 3，再竖 2，总长 5。','Travel 3 horizontally and 2 vertically for a total of 5.'],
 ['从根到规则第二层叶中心，长度是多少？','How far is a regular second-level leaf from the root?',recursive.paths[0].length,'第二层再走 1.5 + 1，总长 7.5。','Level two adds 1.5 + 1 to 5, giving 7.5.'],
 ['把 D 移到 (10,7)，d=1，偏斜是多少？','Move D to (10,7) with d=1. What is the skew?',offset.skew,'接入长 2，最长路径 7，最短 5，相差 2。','The attachment adds 2. Latest minus earliest is 7 − 5 = 2.'],
 ['在偏移 D 的情境中，CLK 移到 (4,4)，d=1。D 何时到达？','Keep displaced D and move CLK to (4,4), with d=1. When does D arrive?',lead.max,'每条路径先走公共引线 2；对 D 是 2 + 5 + 2 = 9。','All paths acquire a shared lead of 2. D arrives at 2 + 5 + 2 = 9.'],
 ['此时单位线延迟改为 0.25，新偏斜是多少？','Change the wire delay to 0.25 in that case. What is the new skew?',lead.skew*.25,'最长和最短相差 2 个长度单位，乘 0.25，偏斜为 0.5。','The path-length spread is 2. Multiply by 0.25 to obtain 0.5 time units.']
];
let solved=[];
try{const v=JSON.parse(stored('solved'));if(Array.isArray(v))solved=[...new Set(v.filter(i=>Number.isInteger(i)&&i>=0&&i<6))]}catch{}
const attempts=new Map();
function feedback(i){
 const q=questions[i],status=$('feedback-'+i);
 if(!attempts.has(i)){status.textContent=solved.includes(i)?tr('已完成。','Completed.'):'';return}
 status.textContent=(attempts.get(i)?tr('正确。','Correct. '):tr('再试一次。','Try again. '))+tr(q[3],q[4]);
}
function refreshExercises(){
 questions.forEach((q,i)=>{$('q-'+i).textContent=tr(q[0],q[1]);$('check-'+i).textContent=tr('检查答案','Check answer');feedback(i)});
 $('progress').textContent=solved.length+' / 6 '+tr('已完成','completed');
}
for(const [i,q] of questions.entries()){
 const item=document.createElement('article');item.className='question';
 item.innerHTML='<h3 id="q-'+i+'"></h3><form><input type="number" step="any" required aria-labelledby="q-'+i+'"><button id="check-'+i+'"></button></form><p class="feedback" role="status" id="feedback-'+i+'"></p>';
 $('questions').append(item);
 item.querySelector('form').onsubmit=e=>{
  e.preventDefault();const ok=item.querySelector('input').valueAsNumber===q[2];attempts.set(i,ok);
  if(ok&&!solved.includes(i)){solved.push(i);save('solved',JSON.stringify(solved))}
  refreshExercises();
 };
}
$('clear').onclick=()=>{solved=[];attempts.clear();save('solved','[]');document.querySelectorAll('.question input').forEach(n=>n.value='');refreshExercises()};
function translate(){
 document.documentElement.lang=language==='en'?'en':'zh-CN';
 document.title=tr('H 树与时钟偏斜','Clock skew in an H-tree')+' · CTS 04';$('language').value=language;
 for(const n of document.querySelectorAll('[data-zh]'))n.innerHTML=n.dataset[language];
 for(const n of document.querySelectorAll('[data-local]'))n.href=n.dataset.local+'?lang='+language;
 validate();render();refreshExercises();
}
$('language').onchange=e=>{
 language=e.target.value;save('language',language);const u=new URL(location.href);u.searchParams.set('lang',language);history.replaceState(null,'',u);translate();
 document.dispatchEvent(new CustomEvent('lessonlanguagechange',{detail:{language}}));
};
load('regular');translate();plot($('hero'),regular,example(),2,'D');initLessonPlayer();
