"""Independent per-sink descent through nested rectangles (Python standard library)."""
from math import isfinite


def number(value):
    return type(value) in (int, float) and isfinite(value)


def solve(case):
    box = case['box']
    if len(box) != 4 or not all(map(number, box)):
        raise ValueError('box')
    left, bottom, right, top = box
    if not left < right or not bottom < top:
        raise ValueError('box')
    depth = case['depth']
    if type(depth) != int or not 1 <= depth <= 3:
        raise ValueError('depth')
    delay = case['delay']
    if not number(delay) or delay < 0:
        raise ValueError('delay')

    def inside(x, y):
        return number(x) and number(y) and left <= x <= right and bottom <= y <= top

    sx, sy = case['source']
    if not inside(sx, sy):
        raise ValueError('source')
    if not case['sinks']:
        raise ValueError('sinks')
    paths = {}
    for sink in case['sinks']:
        key, x, y = sink['id'], sink['x'], sink['y']
        if not isinstance(key,str) or not key.strip() or key in paths or not inside(x, y):
            raise ValueError('sink')
        a,b,c,d = box
        mx,my = a/2+c/2,b/2+d/2
        points = [(sx,sy),(mx,sy),(mx,my)]
        for _ in range(depth):
            if x >= mx: a = mx
            else: c = mx
            if y >= my: b = my
            else: d = my
            nx,ny = a/2+c/2,b/2+d/2
            points.extend([(nx,my),(nx,ny)])
            mx,my = nx,ny
        points.extend([(x,my),(x,y)])
        length = sum(abs(q[0]-p[0])+abs(q[1]-p[1]) for p,q in zip(points,points[1:]))
        arrival = length*delay
        if not isfinite(arrival):
            raise ValueError('range')
        paths[key] = dict(length=length,arrival=arrival,points=points)
    arrivals = [p['arrival'] for p in paths.values()]
    return dict(paths=paths,skew=max(arrivals)-min(arrivals))
