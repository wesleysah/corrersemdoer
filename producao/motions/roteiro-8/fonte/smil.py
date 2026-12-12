"""Congela SVG com animações SMIL num instante t (pure function of time)."""
import re, xml.etree.ElementTree as ET
NS='http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
ET.register_namespace('xlink','http://www.w3.org/1999/xlink')
NUM=re.compile(r'-?\d*\.?\d+(?:e-?\d+)?')

def _bez(x1,y1,x2,y2,x):
    # resolve t para x na cubic bezier (0,0)(x1,y1)(x2,y2)(1,1)
    lo,hi=0.0,1.0
    for _ in range(40):
        m=(lo+hi)/2
        bx=3*(1-m)**2*m*x1+3*(1-m)*m*m*x2+m**3
        if bx<x: lo=m
        else: hi=m
    m=(lo+hi)/2
    return 3*(1-m)**2*m*y1+3*(1-m)*m*m*y2+m**3

def _lerp_str(a,b,q):
    na=NUM.findall(a); nb=NUM.findall(b)
    if len(na)!=len(nb): return a if q<0.5 else b
    it=iter([float(x)+(float(y)-float(x))*q for x,y in zip(na,nb)])
    return NUM.sub(lambda m: f'{next(it):.3f}', a)

def _dur(s):
    s=s.strip()
    if s.endswith('ms'): return float(s[:-2])/1000
    if s.endswith('s'): return float(s[:-1])
    return float(s)

def value_at(an,t):
    vals=[v.strip() for v in an.get('values','').split(';') if v.strip()!='']
    if not vals:
        vals=[an.get('from',''),an.get('to','')]
    dur=_dur(an.get('dur','1s'))
    begin=an.get('begin','0s')
    try: b=_dur(begin)
    except Exception: b=0
    tt=t-b
    if tt<0:
        return None
    rep=an.get('repeatCount')
    if rep=='indefinite': p=(tt%dur)/dur
    else:
        n=float(rep) if rep else 1
        if tt>=dur*n: p=1.0 if an.get('fill')=='freeze' else None
        else: p=(tt%dur)/dur
        if p is None: return None
    n=len(vals)
    kt=an.get('keyTimes')
    kts=[float(x) for x in kt.split(';')] if kt else [i/(n-1) for i in range(n)] if n>1 else [0]
    mode=an.get('calcMode','linear')
    if n==1: return vals[0]
    if mode=='discrete':
        i=max(j for j in range(n) if kts[j]<=p+1e-9); return vals[i]
    i=0
    while i<n-2 and p>kts[i+1]: i+=1
    seg=kts[i+1]-kts[i]
    q=0 if seg<=0 else (p-kts[i])/seg
    q=min(1,max(0,q))
    if mode=='spline' and an.get('keySplines'):
        sp=[[float(x) for x in s.replace(',',' ').split()] for s in an.get('keySplines').split(';') if s.strip()]
        if i<len(sp): q=_bez(*sp[i],q)
    return _lerp_str(vals[i],vals[i+1],q)

def freeze(svg_text,t):
    root=ET.fromstring(svg_text)
    parent={c:p for p in root.iter() for c in p}
    tag=lambda e:e.tag.split('}')[-1]
    for an in [e for e in root.iter() if tag(e) in ('animate','animateTransform','set')]:
        p=parent[an]
        v=value_at(an,t)
        if v is not None:
            if tag(an)=='animateTransform':
                tr=f"{an.get('type','translate')}({v})"
                if an.get('additive')=='sum': p.set('transform',(p.get('transform','')+' '+tr).strip())
                else: p.set('transform',tr) if not p.get('_tsmil') else p.set('transform',p.get('transform')+' '+tr)
                p.set('_tsmil','1')
            else:
                p.set(an.get('attributeName'),v)
        p.remove(an)
    for e in root.iter():
        if '_tsmil' in e.attrib: del e.attrib['_tsmil']
    return ET.tostring(root,encoding='unicode')

def inner(svg_text,t):
    """retorna (viewBox, conteúdo interno) congelado"""
    s=freeze(svg_text,t)
    root=ET.fromstring(s)
    vb=root.get('viewBox')
    body=''.join(ET.tostring(c,encoding='unicode') for c in root)
    body=body.replace(' xmlns="http://www.w3.org/2000/svg"','').replace('ns0:','')
    return vb,body
