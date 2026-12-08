"""Render the geometry and arrival times exported by the web model."""
import argparse
import json
from pathlib import Path
from PIL import ImageDraw
from film_common import Film, TEAL, GOLD, MUTED, IVORY, FAINT, PANEL, ease, mix, n

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'video/data.json').read_text())
CASES = {'recurse':'recursive', 'offset':'offset', 'source':'lead', 'limits':'teacher'}


def renderer(film):
    def tr(zh, en):
        return en if film.lang == 'en' else zh

    def frame(t):
        im, scene = film.frame_shell(t)
        draw = ImageDraw.Draw(im)
        kind = scene['kind']
        p = (t-scene['start'])/scene['duration']
        fraction = max(0, min(1, p/0.87))
        data = DATA[CASES.get(kind, 'regular')]
        nodes = data['nodes']
        def point(node):
            return (180 + 73*node['x'], 783 - 58*node['y'])
        def segment(a,b,amount,color,width):
            x,y=point(nodes[a]);xx,yy=point(nodes[b])
            if amount>0:
                draw.line((x,y,mix(x,xx,min(1,amount)),mix(y,yy,min(1,amount))),fill=color,width=width)
        draw.rounded_rectangle((130,275,1110,825),16,fill=PANEL,outline=FAINT,width=2)
        for x in range(13):
            draw.line((180+73*x,319,180+73*x,783),fill=FAINT,width=1)
        for y in range(9):
            draw.line((180,783-58*y,1056,783-58*y),fill=FAINT,width=1)
        target = data['paths'][3]
        if kind=='balance':
            target=data['paths'][min(3,int(p*4))]
        if kind=='limits':
            target=data['paths'][min(5,int(p*6))]
        for e in data['edges']:
            a,b,level=e['from'],e['to'],e['stage']
            amount=1
            if kind=='split':
                amount=ease(fraction*2-(0 if nodes[b]['kind']=='fork' else 1))
            if kind=='recurse' and level==2:
                amount=ease(fraction*2-(0 if nodes[b]['kind']=='fork' else 1))
            if kind in ('offset','limits') and level>data['input']['depth']:
                amount=ease(fraction*2-(0 if nodes[b]['kind']=='bend' else 1))
            segment(a,b,amount,TEAL if level<=data['input']['depth'] else GOLD,5)
        if kind in ('arrival','path','balance','source','limits','offset'):
            route=target['route']
            legs=[(a,b) for a,b in zip(route,route[1:]) if point(nodes[a])!=point(nodes[b])]
            for i,(a,b) in enumerate(legs):
                amount=ease(fraction*len(legs)-i) if kind!='balance' else 1
                segment(a,b,amount,GOLD,10)
        for path in data['paths']:
            node=nodes[path['route'][-1]];x,y=point(node)
            draw.ellipse((x-8,y-8,x+8,y+8),fill=IVORY,outline=PANEL,width=2)
            film.text(im,path['id'],x+9,y-33,22,IVORY,True)
        x,y=point(nodes[0]);draw.polygon([(x,y-12),(x+12,y),(x,y+12),(x-12,y)],fill=GOLD)
        film.text(im,'CLK',x+13,y+7,20,GOLD,True)
        title, desc={
            'arrival':(tr('观测量','What we measure'),tr('沿父边累计距离，记录每个端点的到达时间。','Accumulate distance along parent edges and record the arrival at each sink.')),
            'split':(tr('构造第一层','Construct level one'),tr('先向两侧各延伸 W/4，再向上下各延伸 H/4。','Extend by W/4 to each side, then by H/4 up and down.')),
            'path':(tr('追踪 D','Trace sink D'),tr('CLK → 根 → 右分叉 → 右上叶 → D','CLK → root → right fork → upper right leaf → D')),
            'balance':(tr('比较到达时间','Compare arrival times'),tr('四条路径是同一段折线的镜像。','All four paths mirror the same two legs.')),
            'recurse':(tr('第二层','The second level'),tr('在四个象限内重复构造，每个局部矩形为 6 × 4。','Repeat inside four quadrants. Each local rectangle measures 6 × 4.')),
            'offset':(tr('移动 D','Displace D'),tr('新增接入线从 (9, 6) 到 (10, 7)。','The added attachment leads from (9, 6) to (10, 7).')),
            'source':(tr('公共引线','The shared lead'),tr('各条路径先从 (4, 4) 走到 (6, 4)。','Every path starts with the lead from (4, 4) to (6, 4).')),
            'limits':(tr('教材的六个端点','The six teaching sinks'),tr('按几何象限接入；延迟仅由线长给出。','Attach by geometric quadrant. Delay here depends only on wire length.'))
        }[kind]
        film.text(im,title,1170,295,40,TEAL)
        film.paragraph(im,desc,1170,376,600,30)
        if kind=='recurse':
            film.text(im,f"5 + 1.5 + 1 = {n(data['paths'][0]['length'])}",1170,558,34,GOLD,True)
            film.text(im,f"{len(data['leaves'])} "+tr('个叶节点','leaves'),1170,645,32)
        else:
            for i,path in enumerate(data['paths']):
                y=535+i*39
                film.text(im,path['id'],1170,y,23,IVORY,True)
                width=225*path['arrival']/max(1,data['max'])
                draw.rectangle((1230,y+8,1231+width*ease(fraction*2),y+21),fill=GOLD if path['id']==target['id'] else TEAL)
                film.text(im,n(path['arrival']),1490,y,22,IVORY,True)
            film.text(im,tr('偏斜','Skew')+f" = {n(data['max'])} − {n(data['min'])} = {n(data['skew'])}",1170,787,29,GOLD)
        return im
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
