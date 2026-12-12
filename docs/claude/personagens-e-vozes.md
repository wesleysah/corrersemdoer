# Personagens e vozes dos motions

Os personagens vêm da biblioteca `ART` do app (`app/index.html`), em SVG animado. Nas fontes dos motions ela é copiada para `ART.json` (não versionado em `producao/motions/`, porque sai do próprio app). As variações desenhadas para os motions ficam em `base.py` e `props.py` de cada fonte.

## Elenco

| Personagem | Como é | Papel | Arte |
|---|---|---|---|
| **Sonhador** | camisa laranja, corpo mais cheio, sempre com fones de ouvido e a etiqueta de tênis novo "R$ 899" no tênis | o que não sabe nada: compra tudo, acelera no começo, quer pular etapas. É o lado errado em toda comparação | `festa` e `boneco(gordo=True)` |
| **Corredor** | roupa amarela | o sabichão: o lado certo, o que entende e explica | `corre`, `amarelo` |
| **Maratonista** | roupa oficial sempre: top verde e 3 medalhas | a experiente, tem o desafio dela (ex.: só chega a 28 km e quer os 42) | `verde`, `base.boneco(mara)` |
| **Maratonista fortão** | branco, loiro, franjinha caindo à esquerda (de quem olha) sobre a fita vermelha na testa, sem camisa, sarado de corredor (não de musculação), 3 medalhas iguais às da Maratonista, desenho simétrico como o dela; short noite com friso laranja; sem barba, número ou relógio | o que ensina o jeito certo em temas de corpo, força e técnica (ex.: "Correr deixa magrelo?", "Respiração com o Fortão") | `producao/motions/personagens/maratonista-fortao/` |
| **Lampião** | cangaceiro de desenho: chapéu de couro de meia-lua com estrela, óculos redondos, cartucheiras cruzadas e bornais coloridos | personagem convidado do motion do calor (Mossoró, junho de 1927): aparece só na abertura e num tirar de chapéu calado no último segundo, para não encher a cena | `producao/motions/correr-no-calor/fonte/lampiao.py` |
| **Joelho** | o mascote do app | reclama, avisa, faz piada ("Eu avisei", "Dessa vez não fui eu") | `joelho`, `joelhoDor`, `joelhoPlaca` |

Regras fixas:
- O de laranja se chama **Sonhador**, nunca "cheinho" (ele acha pejorativo). Vale para narração, telas, código novo e mensagens. O código antigo ainda tem funções com "cheinho" e "gordo" no nome: não aparecem na tela, mas não usar esses nomes em nada visível.
- Sonhador sempre com fones e etiqueta: `base.FONES = True` e `base.ETIQUETA = True` (as notinhas de música só aparecem com a cara feliz). Referência pronta em `producao/motions/roteiro-7/fonte/`. A etiqueta pode trocar o valor por "$$$" quando o preço atrapalha a piada (`ETI_LABEL`).
- Amarelo é sempre o sabichão, laranja sempre o que não sabe. Única exceção aprovada: o remake da corrida (`corrida-maratona.mp4`), em que ele quis manter a história antiga e o Sonhador vence.
- A Maratonista usa a roupa oficial em todo o vídeo.

## Estilo das histórias

- Ele gosta de humor e de personagens que falam entre si (diálogo, cada um com a própria voz), como em "Cada um tem o seu 42K" e "Inclinar o corpo".
- Humor brasileiro e nordestino funciona (ex.: a lista "sarapatel, buchada de bode, torresmo, dois litros de refrigerante... PROIBIDO!").
- Humor da terra dele (Mossoró, RN): Lampião correndo do sol, asfalto fritando ovo, moletom "pra suar mais". Ele pediu para pesquisar a cidade e a região antes de escrever, para não ficar aleatório.
- A piada é sempre sobre a pressa, a compra exagerada ou a falta de plano, nunca sobre o corpo.

## Vozes (ElevenLabs, modelo eleven_v4)

| Papel | Voz | voice_id |
|---|---|---|
| Narrador e CTA do app | Luciano (Animado e Dinâmico) | FOhTvAmqIK234DPck9zT |
| Sonhador | Zel | O4zHchxaTYyyLhoM3tNt |
| Corredor | Luiz | td1pAqucJKi0fIG1UBXD |
| Joelho (nos diálogos) | Sergio | RGbeQtiShYRDVCrd9b9w |
| Maratonista | Angela | JgC47uWQV1gKpJtcT73r |
| Lampião | "Lampiao", criada no ElevenLabs (senhor nordestino, "caba da peste", sotaque forte; ele escolheu a amostra 1) | Qlxep9a4lknZLl7cAReW |
| Maratonista fortão | Bruno (galã de novela, galanteador, pedido dele) | HDNjMGNzhjXlh3sYMYQI |

- Nos motions só com narração, o Luciano faz tudo, inclusive as falas do Joelho.
- Tags de emoção do eleven_v4 funcionam bem no texto: `[curious]`, `[warmly]`, `[laughs]`, `[sussurro]`.
- Palavra estrangeira: escrever a pronúncia (ex.: "pace" em IPA /peɪs/, "5K" como "cinco cá").
- Como gerar, salvar e limpar o áudio: [fluxo-de-producao.md](fluxo-de-producao.md).
