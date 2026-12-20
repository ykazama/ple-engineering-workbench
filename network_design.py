"""Build connected orthogonal trunks and branches from source-specified geometry."""
from collections import defaultdict
from math import isfinite


def xyz(value):
    if not isinstance(value, (tuple,list)) or len(value) != 3:
        raise ValueError("Expected three coordinates in metres")
    result = tuple(float(v) for v in value)
    if not all(isfinite(v) for v in result):
        raise ValueError("Nonfinite coordinates")
    return result


def copies(item):
    count = item.get("copies", 1)
    if type(count) is not int or not 1 <= count <= 256:
        raise ValueError("Repeat count must be an integer in 1..256")
    step = xyz(item["step"]) if count > 1 else (0,0,0)
    if count > 1 and not any(step):
        raise ValueError("A repeated group requires nonzero spacing")
    for i in range(count):
        yield i, tuple(i * v for v in step)


def shift(point, offset):
    return tuple(round(a+b,8) for a,b in zip(xyz(point),offset))


def expand_objects(items):
    out = []
    for item in items:
        for i, offset in copies(item):
            obj = {k:v for k,v in item.items() if k not in ("copies","step")}
            for key in ("start","end","center"):
                if key in obj:
                    obj[key] = shift(obj[key],offset)
            if item.get("copies",1) > 1:
                obj["name"] = f"{item['name']}-{i+1}"
            out.append(obj)
            if len(out)>2048:
                raise ValueError("Requested design exceeds the element limit")
    return out


def connected_segments(network):
    root = xyz(network["root"])
    z = float(network["elevation"])
    if not isfinite(z):
        raise ValueError("Supply the measured service elevation")
    axis = {"x":0,"y":1}[network["axis"]]
    targets = [xyz(p) for p in network.get("targets",[])]
    spans = []
    for span in network.get("spans",[]):
        for _, offset in copies(span):
            a,b = shift(span["start"],offset),shift(span["end"],offset)
            if sum(u != v for u,v in zip(a,b)) != 1:
                raise ValueError("Each service span must be a nonzero orthogonal segment")
            targets.append(a)
            spans.append((a,b))
    if not targets or len(targets)>512:
        raise ValueError("Supply 1..512 distributed destinations")

    # Group intervals by their supporting line. Split at all endpoint and tee
    # coordinates; overlapping collinear requests then become a single segment.
    lines = defaultdict(list)
    points = set()
    def segment(a,b):
        a,b=xyz(a),xyz(b)
        if a==b:
            return
        dirs=[i for i in range(3) if a[i]!=b[i]]
        if len(dirs)!=1:
            raise ValueError("Nonorthogonal connection")
        d=dirs[0]
        key=(d,tuple(a[i] for i in range(3) if i!=d))
        lines[key].append(tuple(sorted((a[d],b[d]))))
        points.update((a,b))

    origin=(root[0],root[1],z)
    segment(root,origin)
    for target in targets:
        join=list(origin);join[axis]=target[axis]
        on_plane=(target[0],target[1],z)
        segment(origin,join);segment(join,on_plane);segment(on_plane,target)
    for a,b in spans:
        segment(a,b)
    edges=[]
    for (d,fixed),intervals in sorted(lines.items()):
        cuts=sorted({p[d] for p in points if tuple(p[i] for i in range(3) if i!=d)==fixed})
        for low,high in zip(cuts,cuts[1:]):
            if any(a<=low and high<=b for a,b in intervals):
                a=list(fixed);b=list(fixed);a.insert(d,low);b.insert(d,high)
                edges.append((tuple(a),tuple(b)))
    if not edges:
        raise ValueError("No connecting segments")
    graph=defaultdict(set)
    for a,b in edges:graph[a].add(b);graph[b].add(a)
    seen={root};todo=[root]
    while todo:
        for nxt in graph[todo.pop()]-seen:
            seen.add(nxt);todo.append(nxt)
    if not (set(targets)|{p for span in spans for p in span}).issubset(seen):
        raise ValueError("The declared network has unreachable destinations")
    out=[]
    for n,(start,end) in enumerate(edges,1):
        part={k:network[k] for k in ("ifc_class","section","width","height","properties") if k in network}
        part.update(name=f"{network['name']}-{n}", start=start,end=end, system=network["name"])
        out.append(part)
    return out
