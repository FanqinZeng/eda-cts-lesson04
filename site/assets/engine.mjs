/** Coordinates are length units; the scalar wire delay is time per length unit. */
export function example(name='regular') {
 let points=[[3,2],[9,2],[3,6],[9,6]];
 if(name==='recursive') points=Array.from({length:16},(_,i)=>[1.5+3*(i%4),1+2*Math.floor(i/4)]);
 if(name==='offset'||name==='lead') points[3]=[10,7];
 if(name==='teacher') points=[[1,1],[8,1],[1,5],[8,5],[5,3],[6,3]];
 return {box:[0,0,12,8],depth:name==='recursive'?2:1,delay:1,source:[name==='lead'?4:6,4],
  sinks:points.map(([x,y],i)=>({id:String.fromCharCode(65+i),x,y}))};
}

export function solve({box,source,depth,delay,sinks}){
 const numbers=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
 if(!numbers(box,4)) throw Error('box');
 const [x0,y0,x1,y1]=box;
 if(x1<=x0||y1<=y0) throw Error('box');
 const inside=(x,y)=>x>=x0&&x<=x1&&y>=y0&&y<=y1;
 if(!numbers(source,2)||!inside(...source))throw Error('source');
 if(!Number.isInteger(depth)||depth<1||depth>3)throw Error('depth');
 if(!Number.isFinite(delay)||delay<0)throw Error('delay');
 if(!Array.isArray(sinks)||!sinks.length)throw Error('sinks');
 const ids=new Set();
 for(const s of sinks){
  if(!s||typeof s.id!=='string'||!s.id.trim()||ids.has(s.id)||!numbers([s.x,s.y],2)||!inside(s.x,s.y))throw Error('sink');
  ids.add(s.id);
 }
 const nodes=[],edges=[],leaves=[],paths=[];
 function add(parent,x,y,stage,kind){
  const id=nodes.length;
  nodes.push({id,parent,x,y,kind});
  if(parent!==null){
   const p=nodes[parent],length=Math.abs(x-p.x)+Math.abs(y-p.y);
   edges.push({from:parent,to:id,length,stage});
  }
  return id;
 }
 const sx=source[0],sy=source[1],cx=x0/2+x1/2,cy=y0/2+y1/2;
 const clk=add(null,sx,sy,0,'clock'),elbow=add(clk,cx,sy,0,'bend'),root=add(elbow,cx,cy,0,'root');
 function branch(parent,left,bottom,right,top,level,members){
  if(level>depth){
   leaves.push(parent);
   for(const s of members){
    const bend=add(parent,s.x,nodes[parent].y,depth+1,'bend');
    const end=add(bend,s.x,s.y,depth+1,'sink');
    const route=[];
    for(let i=end;i!==null;i=nodes[i].parent)route.unshift(i);
    const length=route.slice(1).reduce((sum,id)=>sum+edges[id-1].length,0);
    paths.push({id:s.id,leaf:parent,route,length,arrival:length*delay});
   }
   return;
  }
  const {x:mx,y:my}=nodes[parent];
  for(const east of [false,true]){
   const a=east?mx:left,b=east?right:mx,x=a/2+b/2;
   const fork=add(parent,x,my,level,'fork');
   for(const north of [false,true]){
    const c=north?my:bottom,d=north?top:my,y=c/2+d/2;
    const child=add(fork,x,y,level,level===depth?'leaf':'center');
    const selected=members.filter(s=>(s.x>=mx)===east&&(s.y>=my)===north);
    branch(child,a,c,b,d,level+1,selected);
   }
  }
 }
 branch(root,...box,1,sinks);
 const order=new Map(sinks.map((s,i)=>[s.id,i]));paths.sort((a,b)=>order.get(a.id)-order.get(b.id));
 const arrivals=paths.map(p=>p.arrival),min=Math.min(...arrivals),max=Math.max(...arrivals);
 if(!Number.isFinite(max))throw Error('range');
 return {nodes,edges,leaves,paths,min,max,skew:max-min};
}
