import {writeFileSync} from 'node:fs';
import {example,solve} from '../site/assets/engine.mjs';
const names=['regular','recursive','offset','lead','teacher'];
const cases=Object.fromEntries(names.map(key=>[key,example(key)]));
function save(name,value){writeFileSync(new URL('../'+name,import.meta.url),JSON.stringify(value,null,2)+'\n')}
save('site/downloads/examples.json',cases);
save('video/data.json',Object.fromEntries(names.map(k=>[k,{input:cases[k],...solve(cases[k])}])));
