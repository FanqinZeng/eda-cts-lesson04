import {writeFileSync} from 'node:fs';
import {example,solve} from '../site/assets/engine.mjs';
import {directRoutes,inspectTree,summarize} from '../site/assets/comparison.mjs';
const names=['regular','recursive','offset','lead','teacher'];
const cases=Object.fromEntries(names.map(key=>[key,example(key)]));
cases.aspect={...example(),box:[0,0,16,4],source:[8,2],
 sinks:example().sinks.map(s=>({...s,x:s.x*4/3,y:s.y/2}))};
cases.third={...example(),depth:3,sinks:Array.from({length:64},(_,i)=>({
 id:'S'+String(i+1).padStart(2,'0'),x:(i%8+.5)*1.5,y:Math.floor(i/8)+.5}))};
cases.scale={...example('lead'),delay:.25};
function save(name,value){writeFileSync(new URL('../'+name,import.meta.url),JSON.stringify(value,null,2)+'\n')}
save('site/downloads/examples.json',cases);
const data={};
for(const [key,input] of Object.entries(cases)){
 const tree=solve(input),direct=directRoutes(input);
 data[key]={input,...tree,...inspectTree(input,tree),direct,directStats:summarize(direct)};
}
save('video/data.json',data);
