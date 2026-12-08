"""Cue-synchronized illustrations. All geometric and timing values come from data.json."""
import argparse
import json
from pathlib import Path
from PIL import ImageDraw
from film_common import Film, TEAL, GOLD, MUTED, IVORY, FAINT, PANEL, ease, mix, n

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/'video/data.json').read_text())
DARK = '#0a2029'
WHITE = '#edf0e9'
CODE = [
 ('建立当前矩形','Enter current rectangle'),
 ('中心 = 边界中点','center = midpoint(bounds)'),
 ('横向分叉 ±W/4','fork horizontally by ±W/4'),
 ('竖向分叉 ±H/4','branch vertically by ±H/4'),
 ('分配端点；中线向右、向上','partition sinks; ties east, north'),
 ('递归处理四个子矩形','recurse into four children'),
 ('深度为零：从叶接入端点','at depth zero: attach sinks'),
]
def lengths(path):
    return [e for e in path['byStage'] if e]

class Illustration:
    def __init__(self,film,t):
        self.film=film
        self.im,self.scene=film.frame_shell(t)
        self.draw=ImageDraw.Draw(self.im)
        cues=self.scene['units']
        self.i=next((i for i,c in enumerate(cues) if t<c['end']),len(cues)-1)
        unit=cues[self.i]
        self.p=max(0,min(1,(t-unit['start'])/unit['duration']))
        self.s=ease(min(1,self.p*1.55))
        self.lang=film.lang
        self.draw.rounded_rectangle((94,263,1108,841),18,fill=PANEL)
        self.draw.rounded_rectangle((1130,263,1827,841),18,fill=DARK,outline=FAINT,width=2)

    def tr(self,z,e):return e if self.lang=='en' else z

    def text(self,x,y,value,size=30,color=IVORY,width=640,mono=False):
        size=self.film.fit_size(value,width,size,mono)
        self.film.text(self.im,value,x,y,size,color,mono)

    def header(self,left,right):
        self.text(125,288,left,28,TEAL,945)
        self.text(1163,288,right,30,TEAL)
        self.draw.line((1168,348,1788,348),fill=FAINT,width=2)

    def rows(self,rows,active=None,start=388,gap=74):
        for j,(name,value) in enumerate(rows):
            y=start+j*gap
            if j==active:self.draw.rounded_rectangle((1157,y-8,1798,y+47),8,fill=PANEL)
            self.text(1176,y,name,25,GOLD if j==active else MUTED,334)
            self.text(1514,y,value,27,IVORY,272,True)

    def code(self,active):
        for j,labels in enumerate(CODE):
            y=374+j*44
            if j==active:self.draw.rounded_rectangle((1157,y-6,1798,y+37),6,fill=PANEL)
            self.text(1170,y,f'{j+1:02}',21,GOLD if j==active else MUTED,45,True)
            self.text(1230,y,self.tr(*labels),24,GOLD if j==active else MUTED,555)

    def bottom(self,zh,en):
        text=self.tr(zh,en)
        for j,line in enumerate(self.film.wrap(text,25,604)):
            self.text(1172,712+j*36,line,25,IVORY,610)

    def geometry(self,c,*,bounds=None,rect=None,edges=None,highlight=None,identity=None,
                 sinks=True,labels=(),source=True,axis=True,base=True,guide=None):
        box=bounds or c['input']['box']
        a,b,d,e=box
        scale=min(855/(d-a),357/(e-b))
        cx,cy=599,581
        def xy(x,y):return cx+(x-(a+d)/2)*scale,cy-(y-(b+e)/2)*scale
        def line(p,q,color,wide=4,fraction=1):
            x,y=xy(*p);xx,yy=xy(*q)
            if fraction>0:self.draw.line((x,y,mix(x,xx,fraction),mix(y,yy,fraction)),fill=color,width=wide)
        def outline(r,col,width):
            x,y,xx,yy=r
            self.draw.rectangle((*xy(x,yy),*xy(xx,y)),outline=col,width=width)
        def dot(p,r,color):
            x,y=xy(*p);self.draw.ellipse((x-r,y-r,x+r,y+r),fill=color)
        def coord(node_id):
            v=c['nodes'][node_id];return v['x'],v['y']
        def in_box(pos):
            return a<=pos[0]<=d and b<=pos[1]<=e
        if base:
            outline(box,MUTED,2)
            if axis:
                for k in range(1,4):
                    x=mix(a,d,k/4);y=mix(b,e,k/4)
                    line((x,b),(x,e),FAINT,1);line((a,y),(d,y),FAINT,1)
            self.text(131,783,f'({n(a)}, {n(b)})',21,MUTED,210,True)
            self.text(810,783,f'({n(d)}, {n(e)})',21,MUTED,250,True)
        if rect:outline(rect,GOLD,4)
        for edge in c['edges'] if edges is None else edges:
            p,q=coord(edge['from']),coord(edge['to'])
            if in_box(p) and in_box(q):line(p,q,FAINT if highlight else TEAL,4)
        if highlight:
            for start,end,frac in highlight:
                if in_box(start) and in_box(end):line(start,end,GOLD,8,frac)
        if guide:
            for p,q in guide:line(p,q,MUTED,2)
        if sinks:
            for sk in c['input']['sinks']:
                pos=(sk['x'],sk['y'])
                if not in_box(pos):continue
                dot(pos,7 if sk['id'] in labels else 4,IVORY if sk['id'] not in labels else GOLD)
                if sk['id'] in labels:
                    x,y=xy(*pos);self.text(x+9,y-25,sk['id'],21,IVORY,94,True)
        if identity:
            x,y=xy(*identity)
            self.draw.ellipse((x-12,y-12,x+12,y+12),outline=GOLD,width=4)
        if source and in_box(c['input']['source']):
            x,y=xy(*c['input']['source'])
            self.draw.polygon([(x,y-9),(x+9,y),(x,y+9),(x-9,y)],fill=GOLD)
            self.text(x+10,y+8,'CLK',19,IVORY,85,True)

    def histogram(self,c,mode,active,trace=''):
        # Same time scale across both series. Bar height is a count of sink identities.
        cd=c['directStats'];ch=c['h']
        bins=sorted(set(v['time'] for v in cd['bins']+ch['bins']))
        times=[190+(value-bins[0])*780/(bins[-1]-bins[0]) for value in bins]
        for j,time in enumerate(bins):
            x=times[j];self.text(x-21,753,n(time),24,MUTED,95,True)
        self.text(129,794,self.tr('到达时间（时间单位）','Arrival time (time units)'),22,MUTED,670)
        charts=[(cd,self.tr('独立直达','Direct HV'),TEAL,523),(ch,'H-tree',GOLD,716)]
        for j,(stats,label,color,base) in enumerate(charts):
            self.text(128,base-167,label,24,color,460)
            self.draw.line((152,base,1052,base),fill=MUTED,width=2)
            if j not in mode:continue
            for group in stats['bins']:
                count=group['count'];x=times[bins.index(group['time'])]
                # Dot strips at a common scale: each dot represents exactly one sink.
                howmany=min(count,int(self.s*count+0.99)) if j==active else count
                for k in range(howmany):
                    xx=x+((k%4)-1.5)*16;yy=base-17-(k//4)*18
                    self.draw.ellipse((xx-6,yy-6,xx+6,yy+6),fill=color)
                if howmany==count:self.text(x-21,base-125,f'×{count}',21,color,85,True)

def path(c,id):return next(p for p in c['paths'] if p['id']==id)
def coords(c,i):
    v=c['nodes'][i];return v['x'],v['y']
def trace(c,id,progress,reverse=False,stage=None):
    route=path(c,id)['route']
    pairs=[(coords(c,a),coords(c,b)) for a,b in zip(route,route[1:]) if coords(c,a)!=coords(c,b) and (stage is None or c['edges'][b-1]['stage']==stage)]
    if reverse:pairs=[(q,p) for p,q in reversed(pairs)]
    return animate(pairs,progress)
def animate(pairs,progress):
    return [(p,q,max(0,min(1,progress*len(pairs)-j))) for j,(p,q) in enumerate(pairs)]
def edge_pairs(c,edges):return [(coords(c,e['from']),coords(c,e['to'])) for e in edges]
def layer(c,k):return [e for e in c['edges'] if e['stage']==k and e['length']>0]
def stats_rows(v,c):
    tr=v.tr
    return [(tr('最早到达','Earliest arrival'),n(c['min'])),(tr('最迟到达','Latest arrival'),n(c['max'])),(tr('偏斜','Skew'),n(c['skew']))]

def construction(v,k):
    i,s,tr=v.i,v.s,v.tr
    c=DATA['regular'];box=c['input']['box'];root=c['regions'][0]
    p=path(c,'D');left=layer(c,1)
    big=DATA['recursive']
    if k=='arrival':
        v.header(tr('从源经过父边到达端点','From source to sink along parent edges'),tr('计时模型','Timing model'))
        v.geometry(c,highlight=trace(c,'D',s),labels=['D'])
        v.rows([(tr('端点 D 的路程','D path length'),n(p['length'])),(tr('单位线延迟','Delay per unit'),n(c['input']['delay'])),(tr('四端点偏斜','Four-sink skew'),n(c['skew']))],i)
        v.bottom('t = L × d；偏斜 = 最迟 − 最早','t = L × d; skew = latest − earliest')
    elif k=='arguments':
        v.header(tr('调用参数','Call arguments'),tr('构造递归 H','Build a recursive H'))
        v.geometry(c,edges=[],rect=box if i==0 else None,identity=coords(c,root['id']) if i==1 else None,sinks=i==2,source=i!=0,labels=['A','B','C','D'])
        v.code([0,1,0][i])
        value=[f"box = {box}",f"root = {coords(c,root['id'])}",f"depth = {root['remaining']}     N = {len(c['paths'])}"][i]
        v.bottom(value,value)
    elif k=='split':
        v.header(tr('水平与竖直分叉','Horizontal and vertical splits'),tr('执行构造步骤','Execute the construction'))
        horizontal=[e for e in left if c['nodes'][e['to']]['kind']=='fork']
        vertical=[e for e in left if e not in horizontal]
        active=[horizontal,vertical,left][i]
        v.geometry(c,edges=[] if i!=1 else horizontal,highlight=animate(edge_pairs(c,active),s),sinks=i==2,labels=['D'])
        v.code([2,3,3][i])
        w,h=horizontal[0]['length'],vertical[0]['length']
        z,e=[(f'W/4 = {n(w)}',f'W/4 = {n(w)}'),(f'H/4 = {n(h)}',f'H/4 = {n(h)}'),(f'{len(horizontal)} 横 + {len(vertical)} 竖 = {len(left)} 条边',f'{len(horizontal)} horizontal + {len(vertical)} vertical = {len(left)} edges')][i]
        v.bottom(z,e)
    elif k=='membership':
        c=DATA['teacher'] if i else c
        sid='F' if i else 'D';p=path(c,sid);reg=next(r for r in c['regions'] if r['id']==p['leaf'])
        v.header(tr('所属象限与接入线','Quadrant assignment and attachment'),tr('按位置分配','Partition by position'))
        v.geometry(c,rect=reg['box'],edges=layer(c,1),highlight=trace(c,sid,s,stage=2) if i==2 else None,labels=[sid],identity=coords(c,p['leaf']))
        v.code([4,4,6][i])
        coord=coords(c,p['route'][-1]);leaf=coords(c,p['leaf'])
        v.bottom(f'{sid} {coord} → 叶 {leaf}',f'{sid} {coord} → leaf {leaf}')
    elif k=='path':
        v.header(tr('按节点身份追踪','Trace by node identity'),tr('沿父边累计','Sum the parent edges'))
        target='D' if i<2 else c['paths'][min(3,int(s*4))]['id']
        v.geometry(c,highlight=trace(c,target,s if i==1 else 1,reverse=i==1),identity=coords(c,p['leaf']) if i==0 else None,labels=[target])
        v.rows([(a['id'],f"L = {n(a['length'])}") for a in c['paths']],next(j for j,a in enumerate(c['paths']) if a['id']==target))
        v.bottom(*[(tr('D 与叶中心重合；接入线长为零。','D coincides with its leaf: zero tail length.'),)*2,(tr('回溯路径：D → 右分叉 → 根。','Trace backward: D → right fork → root.'),)*2,(f"偏斜 = {n(c['max'])} − {n(c['min'])} = {n(c['skew'])}",f"Skew = {n(c['max'])} − {n(c['min'])} = {n(c['skew'])}")][i])
    elif k=='recurse':
        c=big
        regions=[r for r in c['regions'] if r['stage']==1]
        ne=regions[-1];box=ne['box']
        v.header(tr('右上子调用','Upper-right recursive call') if i<2 else tr('逐个返回四个子调用','Return from four child calls'),tr('局部递归','Local recursion'))
        first=layer(c,1);second=layer(c,2)
        local=[e for e in second if all(box[0]<=x<=box[2] and box[1]<=y<=box[3] for x,y in edge_pairs(c,[e])[0])]
        local.sort(key=lambda e:c['nodes'][e['to']]['kind']!='fork')
        if i==0:v.geometry(c,rect=box,edges=first,sinks=False,identity=coords(c,ne['id']))
        elif i==1:v.geometry(c,bounds=box,rect=box,edges=[],source=False,highlight=animate(edge_pairs(c,local),s),identity=coords(c,ne['id']))
        else:v.geometry(c,edges=first,highlight=animate(edge_pairs(c,second),s),labels=['P'])
        v.code([5,2 if s<2/len(local) else 3,5][i])
        # Grow the two horizontal forks before their four vertical legs in the close-up.
        right=path(c,'P');parts=lengths(right)
        info=[f"box = {box}",f"ΔL = {n(local[0]['length'])} + {n(next(e['length'] for e in local if c['nodes'][e['to']]['kind']=='leaf'))}",f"L = {n(parts[0])} + {n(parts[1])} = {n(right['length'])}"][i]
        v.bottom(info,info)
    else:
        c=[big,DATA['third'],DATA['third']][i];stage=2 if i==0 else 3
        chosen=c['paths'][-1];parts=lengths(chosen)
        v.header(tr('每层的根到叶增量','Root-to-leaf increments'),tr('递归级数','A geometric series'))
        v.geometry(c,edges=[e for e in c['edges'] if e['stage']<=stage],highlight=trace(c,chosen['id'],s,stage=stage) if i<2 else trace(c,chosen['id'],s),labels=[chosen['id']])
        v.rows([(tr(f'第 {j+1} 层增量',f'Level {j+1} adds'),'+ '+n(length)) for j,length in enumerate(parts)]+[(tr('叶数','Leaf count'),str(len(c['leaves'])))],len(parts) if i==2 else stage-1)
        info=' + '.join(map(n,parts))+' = '+n(chosen['length']);v.bottom(info,info)

def comparison(v,k):
    c=DATA['recursive'];i,s,tr=v.i,v.s,v.tr
    direct=c['directStats'];h=c['h'];routes=c['direct']
    if k=='direct':
        target=routes[min(len(routes)-1,int(v.p*len(routes)))] if i==0 else next(p for p in routes if p['id']==['','F','A'][i])
        points=target['points'];pairs=list(zip(points,points[1:]))
        v.header(tr('每个端点各走一条最短 HV 线','One shortest HV route per sink'),tr('独立直达基线','Independent direct baseline'))
        v.geometry(c,edges=[],highlight=animate(pairs,1 if i==0 else s),labels=[target['id']])
        horizontal=abs(points[1][0]-points[0][0]);vertical=abs(points[2][1]-points[1][1])
        v.rows([(tr('当前端点','Selected sink'),target['id']),(tr('水平差','Horizontal distance'),n(horizontal)),(tr('垂直差','Vertical distance'),n(vertical)),(tr('到达时间','Arrival'),n(target['arrival']))],0 if i==0 else 3)
        v.bottom(f"相同源点与 {len(routes)} 个端点；d = {n(c['input']['delay'])}。",f"Same source and {len(routes)} sinks; d = {n(c['input']['delay'])}.")
    elif k=='balance':
        v.header(tr('每个圆点代表一个端点','Each dot represents one sink'),tr('相同输入的到达时间','Arrival times on identical inputs'))
        if i<2:
            v.histogram(c,[0] if i==0 else [0,1],i)
            stats=[direct,h][i]
            v.rows(stats_rows(v,stats)+[(tr('端点数','Sink count'),str(len(routes)))],2)
        else:
            v.histogram(c,[0,1],None)
            rows=[]
            for name in ['F','A']:
                dp=next(r for r in routes if r['id']==name);hp=path(c,name)
                rows.append((name+'   HV → H',f"{n(dp['arrival'])} → {n(hp['arrival'])}"))
            v.rows(rows,0)
        v.bottom(*[('直达：按每个端点的到达时间分栏。','Direct: group sinks by individual arrival time.'),('H 树：同一时间栏容纳全部端点。','H-tree: every sink lands in the same time bin.'),('角落 A 不变；近点 F 增加路程。','Corner A is unchanged. Nearby F travels farther.')][i])
    else:
        use_direct=i==0
        paths=routes if use_direct else c['paths']
        idx=min(len(paths)-1,int(s*len(paths)))
        current=paths[idx];prefix=sum(p['length'] for p in paths[:idx+1])
        pair=list(zip(current['points'],current['points'][1:])) if use_direct else []
        v.header(tr('逐点行程累计','Sum separate sink journeys'),tr('重复计入共享段','Count shared segments per journey'))
        if i<2:
            v.geometry(c,edges=[] if use_direct else c['edges'],highlight=animate(pair,1) if use_direct else trace(c,current['id'],1),labels=[current['id']])
            v.rows([(tr('当前端点','Current sink'),current['id']),(tr('单点行程','Current journey'),n(current['length'])),(tr('已计端点','Sinks counted'),f'{idx+1} / {len(paths)}'),(tr('当前小计','Running sum'),n(prefix))],3)
        else:
            v.histogram(c,[0,1],None)
            v.rows([('HV  Σ L(i)',n(direct['budget'])),('H  Σ L(i)',n(h['budget'])),(tr('HV 平均路程','HV mean length'),n(direct['meanLength'])),(tr('H 平均路程','H mean length'),n(h['meanLength']))])
        v.bottom(*[('每个直达行程独立计数一次。','Count each direct journey once.'),('每条源到叶的行程都要计入公共段。','Include shared edges once per source-to-leaf trip.'),('逐点行程之和不提供去重物理线长。','Per-sink sums do not determine unique physical wire length.')][i])

def case_study(v,k):
    i,s,tr=v.i,v.s,v.tr
    if k=='aspect':
        c=DATA['regular'] if i==0 and v.p<.35 else DATA['aspect']
        p=path(c,'D');segments=layer(c,1);w=c['input']['box'][2];h=c['input']['box'][3]
        v.header(tr('按同一坐标比例作图','Draw both axes to the same scale'),tr('观察矩形宽高比','Inspect the aspect ratio'))
        v.geometry(c,highlight=trace(c,'D',s) if i!=2 else trace(c,c['paths'][min(3,int(s*4))]['id'],1),labels=['A','B','C','D'])
        v.rows([(tr('宽 × 高','Width × height'),f'{n(w)} × {n(h)}'),(tr('水平段','Horizontal leg'),n(w/4)),(tr('竖直段','Vertical leg'),n(h/4)),(tr('各条路径','Each path'),n(p['length']))],[0,1,3][i])
        v.bottom(f"偏斜 = {n(c['skew'])}",f"Skew = {n(c['skew'])}")
    elif k=='offset':
        c=DATA['offset'];baseline=DATA['regular'];p=path(c,'D')
        old=coords(baseline,path(baseline,'D')['route'][-1]);new=coords(c,p['route'][-1])
        v.header(tr('固定 H 骨架，仅移动 D','Hold the backbone fixed; move only D'),tr('分离骨架与尾段','Separate the backbone and tail'))
        if i==0:
            # Animate the sink position; intermediate frames show geometry only.
            test={**c,'input':{**c['input'],'sinks':[dict(a) for a in c['input']['sinks']]}}
            pos=tuple(mix(a,b,s) for a,b in zip(old,new));test['input']['sinks'][-1].update(x=pos[0],y=pos[1])
            v.geometry(test,edges=layer(c,1),labels=['D'],guide=[(old,pos)])
            v.rows([(tr('原坐标','Original position'),str(old)),(tr('目标坐标','Target position'),str(new)),(tr('骨架长度','Backbone length'),n(p['byStage'][1]))],1)
        else:
            v.geometry(c,edges=layer(c,1),highlight=trace(c,'D',s,stage=2) if i==1 else trace(c,'D',s),labels=['D'],identity=old)
            v.rows([(tr('骨架长度','Backbone length'),n(p['byStage'][1])),(tr('接入线长','Attachment length'),n(p['byStage'][2])),(tr('D 到达时间','Arrival at D'),n(p['arrival'])),(tr('四端点偏斜','Four-sink skew'),n(c['skew']))],1 if i==1 else 3)
        v.bottom(*[('其他三处端点坐标保持原值。','All three other sinks stay in place.'),('从所属叶中心走水平段，再走竖直段。','Walk horizontally then vertically from the assigned leaf.'),('骨架等长：比较最长与最短尾段。','Equal backbones: compare the longest and shortest tails.')][i])
    elif k in ('source','scale'):
        before,after=(DATA['offset'],DATA['lead']) if k=='source' else (DATA['lead'],DATA['scale'])
        c=after;p=path(c,'D')
        source=k=='source'
        v.header(tr('公共源引线','Common lead into the root') if source else tr('固定几何，改变换算系数','Fixed geometry, changed conversion factor'),tr('改变前 → 改变后','Before → after'))
        v.geometry(c,highlight=trace(c,'D',s,stage=0 if source and i==0 else None),labels=['D'],identity=coords(c,c['regions'][0]['id']))
        rows=[]
        if source:rows.append((tr('公共引线长度','Shared lead length'),f"{n(path(before,'D')['byStage'][0])} → {n(p['byStage'][0])}"))
        else:rows.append((tr('单位线延迟','Delay per unit'),f"{n(before['input']['delay'])} → {n(after['input']['delay'])}"))
        for key,name in [('min',tr('最早到达','Earliest arrival')),('max',tr('最迟到达','Latest arrival')),('skew',tr('偏斜','Skew'))]:
            rows.append((name,f'{n(before[key])} → {n(after[key])}'))
        v.rows(rows,[0,2,3][i])
        if source:v.bottom('先走公共引线，再沿 H 骨架前进。','Every sink traverses the lead before the H backbone.')
        else:v.bottom(f"t(D) = {n(p['length'])} × {n(c['input']['delay'])} = {n(p['arrival'])}",f"t(D) = {n(p['length'])} × {n(c['input']['delay'])} = {n(p['arrival'])}")
    else:
        c=DATA['teacher'];current=[['B','D'],['A','C','E','F'],['B','D','F']][i]
        sid=current[min(len(current)-1,int(s*len(current)))]
        v.header(tr('教材六端点布局','Six-sink teaching layout'),tr('端点 / 骨架 + 尾段 = 到达','Sink / backbone + tail = arrival'))
        v.geometry(c,highlight=trace(c,sid,1,stage=2),labels=[a['id'] for a in c['paths']])
        v.rows([(a['id'],f"{n(a['byStage'][1])} + {n(a['byStage'][2])} = {n(a['arrival'])}") for a in c['paths']],next(j for j,a in enumerate(c['paths']) if a['id']==sid),start=373,gap=50)
        v.bottom(f"偏斜 = {n(c['max'])} − {n(c['min'])} = {n(c['skew'])}",f"Skew = {n(c['max'])} − {n(c['min'])} = {n(c['skew'])}")

def conclusion(v):
    i,s,tr=v.i,v.s,v.tr
    v.header(tr('从实验中判断适用条件','Read the conditions from the experiments'),tr('设计取舍','Design trade-offs'))
    if i==0:
        c=DATA['recursive'];v.histogram(c,[0,1],1)
        v.rows([(tr('相同端点数','Same sink count'),str(len(c['paths']))),(tr('直达偏斜','Direct skew'),n(c['directStats']['skew'])),(tr('H 树偏斜','H-tree skew'),n(c['skew']))],2)
        v.bottom('规则端点与叶中心重合，镜像路径等长。','Regular sinks coincide with leaf centers, giving mirrored, equal-length paths.')
    elif i==1:
        c=DATA['teacher'];target='F';v.geometry(c,highlight=trace(c,target,s,stage=2),labels=['F'])
        v.rows([(tr('最短尾段','Shortest tail'),n(min(p['byStage'][-1] for p in c['paths']))),(tr('最长尾段','Longest tail'),n(max(p['byStage'][-1] for p in c['paths']))),(tr('时钟偏斜','Clock skew'),n(c['skew']))],2)
        v.bottom('检查端点分布后，再选择骨架的细分层数。','Inspect sink placement before choosing how deeply to subdivide.')
    else:
        c=DATA['offset'];v.geometry(c,highlight=trace(c,'D',s),labels=['D'])
        v.rows([(tr('骨架线长','Backbone length'),n(path(c,'D')['byStage'][1])),(tr('尾段线长','Tail length'),n(path(c,'D')['byStage'][2])),(tr('D 到达时间','D arrival'),n(path(c,'D')['arrival']))],2)
        v.bottom('实物时序还受负载、缓冲器与绕障走线影响。','Physical timing also depends on loading, buffers and routing detours.')

def renderer(film):
    def frame(t):
        v=Illustration(film,t);kind=v.scene['kind']
        if kind in ('arrival','arguments','split','membership','path','recurse','depth'):construction(v,kind)
        elif kind in ('direct','balance','budget'):comparison(v,kind)
        elif kind in ('aspect','offset','source','scale','teacher'):case_study(v,kind)
        elif kind=='limits':conclusion(v)
        else:raise ValueError(f'Unknown scene {kind}')
        return v.im
    return frame

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--lang',choices=['en','zh'],default='zh')
    parser.add_argument('--stills',action='store_true')
    parser.add_argument('--sample',action='store_true')
    args=parser.parse_args()
    film=Film(ROOT,args.lang)
    frame=renderer(film)
    film.output_materials(frame)
    if args.stills:film.stills(frame)
    else:film.encode(frame,sample=args.sample)
