"""Monta a narração das 6 dicas (aud/dicas.mp3) com pausas curtas e calcula os tempos de cada dica."""
import json
SP = 1.1                          # fala 10% mais rápida
SEG = [(0.0,0.64),(1.06,5.31),(5.9,9.0),(9.62,10.19),(10.58,12.32),(12.75,15.51),(16.02,16.58),(16.87,20.2),(20.71,22.4),(22.64,23.74),
       (24.21,24.89),(25.12,28.0),(28.48,31.32),(31.82,32.95),(33.22,35.69),(36.07,38.61),(39.05,39.9),(40.23,43.46),(43.85,44.86),(45.07,46.04)]
DICAS = [([0],[1],[2]), ([3],[4],[5]), ([6],[7],[8,9]), ([10],[11],[12]), ([13],[14],[15]), ([16],[17],[18,19])]
T0 = 10.95                        # (tempo v) onde começa a primeira dica, igual ao original
G_NOME, G_TROCA, G_DENTRO, G_ENTRE = 0.22, 0.35, 0.15, 0.45
L = lambda i: (SEG[i][1] - SEG[i][0]) / SP
cur = T0; place = []; tips = []
for nome, err, cer in DICAS:
    s = cur
    for i in nome: place.append((i, cur)); cur += L(i)
    cur += G_NOME; x = cur
    for j, i in enumerate(err):
        if j: cur += G_DENTRO
        place.append((i, cur)); cur += L(i)
    cur += G_TROCA; c0 = cur
    for j, i in enumerate(cer):
        if j: cur += G_DENTRO
        place.append((i, cur)); cur += L(i)
    tips.append(dict(s=round(s - 0.15, 3), x=round(x, 3), sw=round(c0 - 0.08, 3), k=round(c0 + 0.3, 3)))
    cur += G_ENTRE
FIM = round(cur - G_ENTRE + 0.5, 3)
json.dump(dict(SP=SP, place=place, tips=tips, fim=FIM, seg=SEG), open('dicas.json', 'w'), indent=1)
print(json.dumps(tips), FIM, 'duracao total ~', round(FIM + 9.75 - 1.0 + 0.4, 2))
