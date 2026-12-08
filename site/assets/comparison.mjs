/** An independent horizontal-then-vertical trip to every sink of an input. */
export function directRoutes({source:[sx,sy],sinks,delay}) {
 return sinks.map(({id,x,y})=>{
  const length=Math.abs(x-sx)+Math.abs(y-sy);
  return {id,length,arrival:length*delay,points:[[sx,sy],[x,sy],[x,y]]};
 });
}

export function summarize(paths) {
 const counts=new Map();
 for(const path of paths) counts.set(path.arrival,(counts.get(path.arrival)||0)+1);
 const bins=[...counts].sort(([a],[b])=>a-b).map(([time,count])=>({time,count}));
 const budget=paths.reduce((sum,p)=>sum+p.length,0);
 return {bins,min:bins[0].time,max:bins.at(-1).time,skew:bins.at(-1).time-bins[0].time,
  budget,meanLength:budget/paths.length};
}

/** Keep the rectangle owned by each parent-identity node for recursive close-ups. */
export function inspectTree(input,tree) {
 const regions=[],byNode=new Map();
 const stages=new Map(tree.edges.map(e=>[e.to,e.stage]));
 for(const node of tree.nodes){
  if(!['root','center','leaf'].includes(node.kind))continue;
  const stage=stages.get(node.id);
  const span=2**stage;
  const width=(input.box[2]-input.box[0])/span,height=(input.box[3]-input.box[1])/span;
  const region={id:node.id,stage,remaining:input.depth-stage,
   parent:node.kind==='root'?null:tree.nodes[node.parent].parent,
   box:[node.x-width/2,node.y-height/2,node.x+width/2,node.y+height/2],children:[]};
  if(region.parent!==null)byNode.get(region.parent).children.push(region.id);
  regions.push(region);byNode.set(node.id,region);
 }
 const paths=tree.paths.map(p=>{
  const legs=p.route.slice(1).map(id=>tree.edges[id-1]);
  const sum=stage=>legs.filter(e=>e.stage===stage).reduce((n,e)=>n+e.length,0);
  return {...p,byStage:Array.from({length:input.depth+2},(_,i)=>sum(i))};
 });
 return {regions,paths,h:summarize(tree.paths)};
}
