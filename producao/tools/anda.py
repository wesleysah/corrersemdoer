import re,json,sys
p='/home/claude/corrersemdoer/app/index.html'; s=open(p).read()
m=re.search(r'const ART = (\{.*?\});\n',s,re.S); A=json.loads(m.group(1))
c=A['corre']
B='#2547B5'; PELE='#F2BE96'; AM='#F6DD2B'
def membro(d,cor,w):
    return f'<path d="{d}" stroke="{B}" stroke-width="{w+8}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def tenis(x,flip=1):
    # tênis apoiado no chão, bico pra frente (direita)
    return (f'<path d="M {x-10} -22 Q {x-10} -8 {x+6} -8 L {x+26} -8 Q {x+30} -20 {x+12} -24 Z" fill="#FFFDF8" stroke="{B}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M {x-8} -12 L {x+26} -12" stroke="#FF6B2C" stroke-width="4"/>')
# corpo e cabeça reaproveitados do corredor
corpo=re.search(r'<path d="M -36 -118 L 36 -118.*?</path>|<path d="M -36 -118 L 36 -118[^>]*/>',c).group(0)
tronco=re.search(r'<rect x="-40" y="-202".*?stroke-linecap="round"/>',c).group(0)  # camiseta + número
cab=re.search(r'<g class="cab">.*?</g>',c).group(0)
# boca: sorriso fechado (caminhada tranquila)
cab=re.sub(r'<path d="M -15 -224 Q 0 -204 15 -224 Z"[^>]*/><path d="M -10 -222 L 10 -222"[^>]*/>',
           f'<path d="M -12 -226 Q 0 -214 12 -226" stroke="{B}" stroke-width="4.5" fill="none" stroke-linecap="round"/>',cab)
svg=(f'<svg viewBox="0 0 300 330" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Bonequinho caminhando"><g transform="translate(150 320)">'
 f'<ellipse cx="0" cy="0" rx="62" ry="9" fill="{B}" opacity="0.16"/>'
 + membro('M -8 -96 L -20 -56 L -30 -18',PELE,16)
 + membro('M 10 -96 L 20 -58 L 24 -18',PELE,16)
 + tenis(-34) + tenis(22)
 + membro('M -36 -180 L -52 -150 L -40 -122',AM,18) + f'<circle cx="-40" cy="-122" r="10" fill="{PELE}" stroke="{B}" stroke-width="4"/>'
 + corpo + tronco
 + membro('M 36 -180 L 54 -152 L 44 -124',AM,18) + f'<circle cx="44" cy="-124" r="10" fill="{PELE}" stroke="{B}" stroke-width="4"/>'
 + cab + '</g></svg>')
A['anda']=svg
s=s[:m.start(1)]+json.dumps(A,ensure_ascii=False)+s[m.end(1):]
open(p,'w').write(s); print(len(svg))
