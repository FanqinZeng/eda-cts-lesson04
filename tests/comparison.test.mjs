import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import test from 'node:test';
import assert from 'node:assert/strict';
const read=name=>JSON.parse(readFileSync(new URL('../'+name,import.meta.url)));
const data=read('video/data.json');
test('same sixteen sinks: H equalizes arrivals while near routes lengthen',()=>{
 const c=data.recursive;
 assert.deepEqual(c.directStats.bins,[2.5,4.5,5.5,7.5].map(time=>({time,count:4})));
 assert.deepEqual(c.h.bins,[{time:7.5,count:16}]);
 assert.deepEqual([c.directStats.budget,c.h.budget],[80,120]);
 assert.equal(c.direct.find(p=>p.id==='F').length,2.5);
 assert.equal(c.direct.find(p=>p.id==='A').length,7.5);
 assert.equal(c.h.max,c.directStats.max);
});
test('64 leaves, skinny rectangle and scaled tail explicitly preserve identities and units',()=>{
 assert.deepEqual(data.third.h.bins,[{time:8.75,count:64}]);
 assert.equal(data.third.paths[63].id,'S64');
 assert.deepEqual(data.third.paths[0].byStage,[0,5,2.5,1.25,0]);
 assert.deepEqual(data.aspect.paths[0].byStage,[0,5,0]);
 assert.deepEqual(data.scale.h.bins,[{time:1.75,count:3},{time:2.25,count:1}]);
 for(const c of Object.values(data)){
  const regions=new Map(c.regions.map(r=>[r.id,r]));
  for(const r of c.regions){
   assert.equal(r.children.length,r.remaining===0?0:4);
   if(r.parent!==null)assert.ok(regions.get(r.parent).children.includes(r.id));
  }
 }
});
test('independent Python checks every exported path and baseline, including row identities',()=>{
 const py=spawnSync('python3',['-c',`
from math import dist
import sys,json
sys.path.insert(0,'site/downloads')
from reference import solve
for case in json.load(sys.stdin).values():
    inputs=case['input']; independent=solve(inputs)
    for s,actual,direct in zip(inputs['sinks'],case['paths'],case['direct']):
        p=independent['paths'][s['id']]; assert s['id']==actual['id']==direct['id']
        assert p['length']==actual['length'] and p['arrival']==actual['arrival']
        assert sum(actual['byStage'])==actual['length']
        a=(inputs['source'][0],inputs['source'][1]); b=(s['x'],a[1]); c=(s['x'],s['y'])
        length=dist(a,b)+dist(b,c)
        assert direct['points']==[list(a),list(b),list(c)] and direct['length']==length
        assert direct['arrival']==length*inputs['delay']
    for key,paths in [('h',case['paths']),('directStats',case['direct'])]:
        from collections import Counter
        bins=Counter(p['arrival'] for p in paths)
        assert case[key]['bins']==[dict(time=t,count=bins[t]) for t in sorted(bins)]
        assert case[key]['budget']==sum(p['length'] for p in paths)
`],{input:JSON.stringify(data),encoding:'utf8'});
 assert.equal(py.status,0,py.stderr);
});
