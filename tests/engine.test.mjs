import test from 'node:test';
import assert from 'node:assert/strict';
import {solve,example} from '../site/assets/engine.mjs';
test('golden lengths and skew',()=>{
 for(const [preset,length,count] of [['regular',5,4],['recursive',7.5,16]]){
  const r=solve(example(preset));
  assert.equal(r.paths.length,count); assert.equal(r.skew,0);
  for(const p of r.paths) assert.equal(p.length,length);
 }
 assert.equal(solve(example('offset')).skew,2);
});
import {spawnSync} from 'node:child_process';
test('rejects malformed geometry, non-finite delay, invalid depth, duplicate identity and empty sinks',()=>{
 for(const delta of [{box:[0,0,0,1]},{box:[1,0,-2,3]},{delay:Infinity},{delay:-1},{depth:0},{depth:4},{depth:1.5},{source:[-0.01,0]},{sinks:[]},{sinks:[{id:'A',x:12.01,y:2}]},{sinks:[{id:'A',x:2,y:2},{id:'A',x:1,y:3}]}]){
  assert.throws(()=>solve({...example(),...delta}));
 }
});
test('coincident endpoints have unique identities and boundary ties go east and north',()=>{
 const c=example();c.sinks=[{id:'Z',x:6,y:4},{id:'root',x:6,y:4}];const r=solve(c);
 assert.equal(r.paths[0].leaf,r.paths[1].leaf);assert.notEqual(r.paths[0].route.at(-1),r.paths[1].route.at(-1));
 const {x,y}=r.nodes[r.paths[0].leaf];assert.deepEqual([x,y],[9,6]);
 for(const p of r.paths)assert.equal(p.length,10);
});
test('translation, scaling and common lead',()=>{
 const c=example('offset');
 const move=(x,y)=>[2*x-3,2*y+5];c.box=[...move(0,0),...move(12,8)];c.source=move(...c.source);c.sinks=c.sinks.map(({id,x,y})=>{const [a,b]=move(x,y);return{id,x:a,y:b}});
 assert.deepEqual(solve(c).paths.map(p=>p.length),[10,10,10,14]);
 assert.equal(solve(example('lead')).skew,2);assert.equal(solve({...c,delay:0}).skew,0);
});
test('144 seeded cases against independent Python, every coordinate in every sink path',()=>{
 let seed=4404;
 const random=()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/2**32};
 const cases=Array.from({length:144},(_,i)=>{
  const c=example('teacher');c.depth=1+i%3;c.delay=random()*4;c.source=[12*random(),8*random()];
  c.sinks.forEach(s=>{s.x=random()*12;s.y=random()*8});return c;
 });
 const py=spawnSync('python3',['-c',"import sys,json;sys.path.insert(0,'site/downloads');from reference import solve;print(json.dumps([solve(c) for c in json.load(sys.stdin)]))"],{input:JSON.stringify(cases),encoding:'utf8',maxBuffer:8e6});
 assert.equal(py.status,0,py.stderr);const references=JSON.parse(py.stdout);
 for(const [i,c] of cases.entries()){
  const r=solve(c),expected=references[i];assert.ok(Math.abs(r.skew-expected.skew)<1e-10);
  assert.equal(r.nodes.length,r.edges.length+1);
  for(const p of r.paths){
   const e=expected.paths[p.id];assert.deepEqual(p.route.map(id=>[r.nodes[id].x,r.nodes[id].y]),e.points);
   assert.ok(Math.abs(p.arrival-e.arrival)<1e-10);assert.ok(Math.abs(p.length-e.length)<1e-10);
  }
 }
});
