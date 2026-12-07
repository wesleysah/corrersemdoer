"""Gera versões animadas (SMIL) do bonequinho correndo e caminhando, no mesmo traço do app."""
import json, math, re

AZ = '#2547B5'; PELE = '#F2BE96'; AMA = '#F6DD2B'

def pts(p): return ' '.join(f'{x:.1f} {y:.1f}' for x, y in p)

P={}
def ciclo(fase, modo):
    if modo == 'longo':
        At, Ka, Kb = 60, 2, 75
        th = math.radians(At * math.sin(fase)); f = (1 + math.cos(fase)) / 2 * (1 - 0.95 * max(0, math.sin(fase)))
        return th, th - math.radians(Ka + Kb * f)
    if modo == 'lento':
        At, Ka, Kb = 52, 6, 60
        th = math.radians(At * math.sin(fase)); f = (1 + math.cos(fase)) / 2 * (1 - 0.9 * max(0, math.sin(fase)))
        return th, th - math.radians(Ka + Kb * f)
    if modo == 'curto':
        At, Ka, Kb = 26, 14, 55
        th = math.radians(At * math.sin(fase)); f = (1 + math.cos(fase)) / 2 * (1 - 0.85 * max(0, math.sin(fase)))
        return th, th - math.radians(Ka + Kb * f)
    if modo in ('corre','curvado','pesado','duros','ofegante','conversa'):
        At, Ka, Kb, Aa, Bb, Bv = 40, 15, 65, 40, 80, 18
    else:
        At, Ka, Kb, Aa, Bb, Bv = 20, 6, 30, 18, 25, 8
    th = math.radians(At * math.sin(fase))
    f = (1 + math.cos(fase)) / 2 * (1 - 0.85 * max(0, math.sin(fase)))
    kap = math.radians(Ka + Kb * f)
    return th, th - kap

def perna(hip, fase, modo):
    th, ts = ciclo(fase, modo)
    k = (hip[0] + 42 * math.sin(th), hip[1] + 42 * math.cos(th))
    p = (k[0] + 44 * math.sin(ts), k[1] + 44 * math.cos(ts))
    return [hip, k, p], math.degrees(ts)

def braco(sh, fase, modo):
    Aa, Bb, Bv = (18, 25, 8) if modo == 'anda' else ((55, 8, 4) if modo == 'duros' else (40, 80, 18))
    a = math.radians(Aa * math.sin(fase))
    g = a + math.radians(Bb + Bv * math.sin(fase))
    e = (sh[0] + 36 * math.sin(a), sh[1] + 36 * math.cos(a))
    h = (e[0] + 32 * math.sin(g), e[1] + 32 * math.cos(g))
    return [sh, e, h]

def gera(base_svg, modo, dur):
    N = 12
    fases = [2 * math.pi * i / N for i in range(N + 1)]
    vals = lambda fn: ';'.join(fn(f) for f in fases)
    an = lambda attr, fn: f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" values="{vals(fn)}"/>'
    def limb(fnp, cor, w):
        d0 = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in fnp(0))
        return (f'<path d="{d0}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
                + an('d', lambda f: 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in fnp(f))) + '</path>')
    def shoe(hip, off):
        tr = lambda f: '{:.1f} {:.1f}'.format(*perna(hip, f + off, modo)[0][2])
        fr_ = 1.05 if modo == 'longo' else 0.55
        rot = lambda f: '{:.1f}'.format(-fr_ * perna(hip, f + off, modo)[1])
        return (f'<g><animateTransform attributeName="transform" type="translate" dur="{dur}s" repeatCount="indefinite" values="{vals(tr)}"/>'
                f'<g><animateTransform attributeName="transform" type="rotate" dur="{dur}s" repeatCount="indefinite" values="{vals(rot)}"/>'
                f'<path d="M -14 -6 Q -14 8 2 8 L 22 8 Q 26 -4 8 -8 Z" fill="#FFFDF8" stroke="{AZ}" stroke-width="4" stroke-linejoin="round"/>'
                f'<path d="M -12 4 L 22 4" stroke="#FF6B2C" stroke-width="4"/></g></g>')
    def hand(sh, off):
        return (f'<circle r="10" fill="{PELE}" stroke="{AZ}" stroke-width="4">'
                + an('cx', lambda f: f'{braco(sh, f + off, modo)[2][0]:.1f}')
                + an('cy', lambda f: f'{braco(sh, f + off, modo)[2][1]:.1f}') + '</circle>')
    HL, HR = (-8, -96), (10, -96); SL, SR = (-36, -180), (36, -180)
    pl = lambda f: perna(HL, f, modo)[0]; pr = lambda f: perna(HR, f + math.pi, modo)[0]
    bl = lambda f: braco(SL, f + math.pi, modo); br = lambda f: braco(SR, f, modo)
    pernas = (limb(pl, AZ, 24) + limb(pl, PELE, 16) + shoe(HL, 0)
              + limb(pr, AZ, 24) + limb(pr, PELE, 16) + shoe(HR, math.pi))
    b_atras = limb(bl, AZ, 26) + limb(bl, AMA, 18) + hand(SL, math.pi)
    b_frente = limb(br, AZ, 26) + limb(br, AMA, 18) + hand(SR, 0)
    tags = re.findall(r'<[^>]+>', base_svg)
    # monta: mantém sombra, short, tronco, cabeça e linhas de velocidade; troca membros e tênis
    s = base_svg
    i_sh = s.find('<ellipse'); i_sh_end = s.find('/>', i_sh) + 2
    i_short = s.find('<path d="M -36 -118')
    i_torso_end = s.find('<path d="M 36 -180')
    i_cab = s.find('<g class="cab">')
    torso = s[i_short:i_torso_end]
    head_tail = s[i_cab:]
    lean = {'curvado': 15}.get(modo, 0)
    head_tail = head_tail.rsplit('</svg>', 1)[0]
    _k = head_tail.rfind('</g>', 0, head_tail.find('<path d="M 40 ') if '<path d="M 40 ' in head_tail else len(head_tail))
    velo = head_tail[_k + 4:]; head_tail = head_tail[:_k]
    cab_extra = ''
    if modo == 'curvado':
        head_tail = '<g transform="rotate(20 0 -205)">' + head_tail + '</g>'
    corpo = b_atras + torso + b_frente + head_tail
    if lean: corpo = f'<g transform="rotate({lean} 0 -100)">' + corpo + '</g>'
    extra = ''
    if modo == 'pesado':
        vals_ = ';'.join('1' if (abs(math.sin(f)) > 0.92 and math.cos(f) < 0) else '0' for f in fases)
        for dx in (-44, 44):
            extra += (f'<g opacity="0" stroke="#E24A15" stroke-width="5" stroke-linecap="round">'
                      f'<animate attributeName="opacity" dur="{dur/2}s" repeatCount="indefinite" values="0;0;0;1;1;0;0;0;0;0;0;0;0"/>'
                      f'<path d="M {dx} -30 l {dx*0.25:.0f} -14"/><path d="M {dx*1.1:.0f} -12 l {dx*0.35:.0f} -2"/></g>')
    amp = {'pesado': 16, 'anda': 2}.get(modo, 5)
    bob = (f'<g><animateTransform attributeName="transform" type="translate" dur="{dur/2}s" repeatCount="indefinite" '
           f'values="0 0;0 -{amp};0 0" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.3 0 0.7 1;0.3 0 0.7 1"/>')
    guia = ''
    if modo in ('longo',) or P.get('guia'):
        guia = '<path d="M 0 -96 L 0 -6" stroke="#E24A15" stroke-width="4" stroke-dasharray="7 7" opacity=".85"/>'
    if P.get('notas'):
        for k,(x,y) in enumerate([(-78,-250),(78,-270)]):
            extra += (f'<g transform="translate({x} {y})"><g><animateTransform attributeName="transform" type="translate" dur="{dur}s" begin="{k*dur/2:.2f}s" repeatCount="indefinite" values="0 6;0 -10;0 6"/>'
                      f'<animate attributeName="opacity" dur="{dur}s" begin="{k*dur/2:.2f}s" repeatCount="indefinite" values="1;.35;1"/>'
                      '<path d="M 0 0 L 0 -26 L 16 -30 L 16 -6" fill="none" stroke="#E24A15" stroke-width="5" stroke-linejoin="round"/><ellipse cx="-4" cy="2" rx="7" ry="5.5" fill="#E24A15"/><ellipse cx="12" cy="-3" rx="7" ry="5.5" fill="#E24A15"/></g></g>')
    if P.get('suor'):
        for k,(x,y) in enumerate([(-52,-262),(58,-250),(-60,-225)]):
            extra += (f'<path d="M {x} {y} q -7 12 0 16 q 7 -4 0 -16 z" fill="#7FB6FF" stroke="#2547B5" stroke-width="2.5">'
                      f'<animateTransform attributeName="transform" type="translate" dur="0.9s" begin="{k*0.3:.1f}s" repeatCount="indefinite" values="0 0;0 26"/>'
                      f'<animate attributeName="opacity" dur="0.9s" begin="{k*0.3:.1f}s" repeatCount="indefinite" values="1;1;0"/></path>')
        extra += ('<g stroke="#2547B5" stroke-width="4" stroke-linecap="round" fill="none"><animate attributeName="opacity" dur="0.5s" repeatCount="indefinite" values="0;1;0"/>'
                  '<path d="M 52 -222 q 14 -4 24 4"/><path d="M 54 -210 q 16 0 26 10"/></g>')
    if P.get('oi'):
        extra += ('<g transform="translate(58 -300)"><animateTransform attributeName="transform" type="translate" dur="1.6s" repeatCount="indefinite" values="58 -300;58 -306;58 -300"/>'
                  '<rect x="0" y="0" width="64" height="40" rx="16" fill="#FFFDF8" stroke="#2547B5" stroke-width="4"/><path d="M 12 38 l -6 14 l 18 -14" fill="#FFFDF8" stroke="#2547B5" stroke-width="4" stroke-linejoin="round"/>'
                  '<rect x="8" y="30" width="20" height="6" fill="#FFFDF8"/><text x="32" y="28" text-anchor="middle" font-family="Sora,Arial,sans-serif" font-weight="800" font-size="22" fill="#2547B5">oi!</text></g>')
    novo = s[:i_sh_end] + bob + pernas + corpo + guia + '</g></g>' + velo + ('<g transform="translate(160 320)">' + extra + '</g>' if extra else '') + '</svg>'
    return novo

def tecnica():
    A = json.load(open('/home/claude/anim/ART.json'))
    out = {k: gera(A['corre'], m, d) for k, m, d in [('certo', 'corre', 0.56), ('longo', 'longo', 0.62), ('curvado', 'curvado', 0.56), ('pesado', 'pesado', 0.56)]}
    P['guia'] = True; out['certo_guia'] = gera(A['corre'], 'corre', 0.56); P['guia'] = False
    out['duros'] = gera(A['corre'], 'duros', 0.56)
    out['lento'] = gera(A['corre'], 'lento', 0.95)
    P['notas'] = True; out['curto'] = gera(A['corre'], 'curto', 0.42); P['notas'] = False
    P['suor'] = True; out['ofegante'] = gera(A['corre'], 'pesado', 0.5); P['suor'] = False
    P['oi'] = True; out['conversa'] = gera(A['corre'], 'corre', 0.6); P['oi'] = False
    json.dump(out, open('/home/claude/anim/ART_tecnica.json', 'w'))

if __name__ == '__main__':
    A = json.load(open('/home/claude/anim/ART.json'))
    json.dump({'corre': gera(A['corre'], 'corre', 0.56), 'anda': gera(A['anda'], 'anda', 1.0)},
              open('/home/claude/anim/ART_novo.json', 'w'))
    print('ok')
