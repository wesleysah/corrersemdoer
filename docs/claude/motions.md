# Motions do Correr Sem Doer: regras visuais

Guia para qualquer motion novo (Reels, Stories, anúncio). Junta o padrão visual tirado dos vídeos aprovados e todas as regras que o Wesley foi dando até 12/12/2026. Quando uma regra daqui conflitar com algo mais antigo do CLAUDE.md, vale esta (é mais recente).

Leia junto: [personagens-e-vozes.md](personagens-e-vozes.md), [fluxo-de-producao.md](fluxo-de-producao.md) e [motions-feitos.md](motions-feitos.md).

## 1. Formato

- Vertical 1080x1920, 30 fps, H.264 yuv420p, AAC 192k. Só celular.
- Layout desenhado em 360x640 (px de CSS) e renderizado em escala 3.
- Sem legenda queimada. Logo pequeno no topo durante as cenas.
- Duração típica: 35 a 70 s. Para Stories, até 60 s (o Stories corta o resto).

## 2. Respiro e diagramação (regra dele, vale para todo motion)

- Usar a skill `diagramacao-texto` em toda peça com texto.
- Diagramação elegante, profissional, com percepção de valor. Nada colado nas bordas, nada encostando em outro elemento, nada exagerado ou escancarado.
- Texto nunca de ponta a ponta. Linha de título com no máximo cerca de 240 px (em 360x640), uns 2/3 da tela, com pelo menos 120 px de margem de cada lado no 1080.
  - Linha grande demais: quebrar em 2 linhas. Ainda grande: 3 linhas. Sempre por sentido, com a mancha equilibrada.
  - Não usar 3 linhas quando cabe bem em 2.
- Frase de apoio dentro do cartão: até cerca de 75% da largura do cartão, senão 2 linhas.
- Corrigir por conta própria espaço vazio, caixa larga demais ou elemento desalinhado, sem esperar ele pedir.
- Conferir quadro a quadro antes de entregar: margens laterais, distância entre logo e cartão, nada encostando.

## 3. Centralização vertical (regra dele, 11/12/2026)

- O conjunto da tela (do logo pequeno no topo até o último elemento de baixo, como a pílula ou o botão) fica centralizado na altura do Reels: o espaço vazio em cima é igual ao de baixo.
- Vale para todas as cenas e para o fecho. Calcular a altura do bloco e pôr o topo em (640 - altura) / 2, em 360x640.
- Medir as duas margens (varredura de pixels, ver `mede.py` nas fontes) e deixar iguais.

## 4. Fecho e CTA

- Direção de conteúdo (pedido dele, 12/12/2026): focar em motions informativos (respiração, postura, posição, técnica, calor), porque são os que a galera salva e manda por direct; os de venda forte não engajam. Fórmula: 90% educativo, humor só se ajudar; no fim, um detalhe de que aquilo tem no app, CTA do Correr Sem Doer e gancho para tocar no link.

- Todo motion termina com CTA suave do app, mesmo os educativos. Nunca fecho mudo: sempre uma narração curta de CTA (ex.: "Corre no seu ritmo, com o Correr Sem Doer. Começa hoje.").
- O fecho mostra o logo grande, uma tela real do app (dentro de um celular simples) e um botão pequeno.
- Botão de CTA pequeno e discreto ("Começar hoje", "Monte o seu"): o anúncio já tem o botão da Meta. Texto 13 a 14 px, altura cerca de 34 px, largura justa ao texto.
- Nenhum motion leva o selo "@corrersemdoer", nem na cartela final ("tem muita informação"). Se um roteiro antigo pede o @, tirar.
- Pode ter enquete simples no fecho ("E você?" com duas pílulas, ex.: "Tô começando" e "Tô voltando").

## 5. Cores

- Chapadas, vibrantes, sem exagero. Sempre contraste entre figura e fundo: figura clara em fundo escuro, escura em fundo claro, cores opostas (roupa azul não vai em fundo azul).
- Conferir o amarelo do Corredor e o laranja do Sonhador contra cada fundo.
- Evitar fundo escuro acinzentado (grafite foi reprovado: escuro demais, sem contraste).
- Variar a paleta no feed: cada motion novo usa outra paleta, escolhida entre as cores que já existem no repositório (app, site, artes). Não inventar cor fora delas.
- Registrar a paleta de cada motion em [motions-feitos.md](motions-feitos.md) para o próximo não repetir.
- Quando ele disser "cores padrão": laranja e azul intercalando, como nos primeiros motions.

### Cores da marca (hex)

| Nome | Hex | Uso |
|---|---|---|
| Azul | #2547B5 | fundo principal, texto dos cartões, traço |
| Noite | #14296F | bordas e sombras sólidas, "sem doer" no fundo laranja |
| Laranja | #E24A15 | fundo alternado, botão |
| Laranja vivo | #FF6B2C | detalhes dos desenhos |
| Amarelo claro | #FFE14A | palavra de destaque, "sem doer" no fundo azul, selos |
| Amarelo | #F6DD2B / #F6D52E | preenchimento, fundo amarelo |
| Creme | #FBF8F0 | texto sobre fundo, palco redondo |
| Branco quente | #FFFDF8 | cartões, balões, pílulas |
| Verde | #22B35E | selo de certo |
| Vermelho | #EE3B2E | selo de errado, ondas de impacto |
| Azul royal | #2F6BEA | fundo alternativo, tela "Caminha" do app |
| Céu | #8CCBEF | fundo claro das artes do app |
| Rosa | #FF8FA3 | fundo alternativo |
| Lavanda | #BFD3FF | fundo claro alternativo |
| Areia | #F2E8D5 | apoio, fundo claro |
| Pele | #F2BE96 | personagens |
| Caixa amarela | #FFF3C4 | fundo de ilustração (certo) |
| Caixa rosada | #FFE3D6 | fundo de ilustração (errado) |

Gradiente padrão (centro em 50% 45%), quando não for chapado:
- Azul: #2C52C4, #2547B5 (55%), #1E3C9E
- Laranja: #F0602A, #E24A15 (55%), #C93D0E

Troca de fundo: círculo que cresce a partir de (180, 352), 0,6 s, easeOutCubic.

## 6. Fonte

- Sora em tudo (Google Fonts, OFL), em TTF estático. Pesos: 800 (títulos, logo, botões), 700 (pílulas), 600 (apoio).
- Título de cena: 30 a 34 px, entrelinha 1,1, tracking -0,045em, creme com a palavra-chave em #FFE14A.
- Título do cartão: 21 a 23 px, 800, tracking -0,04em. Apoio no cartão: 15 px, 600.
- Pílulas e etiquetas: 14 a 16 px, 700/800.
- Sora não tem a seta →: desenhar a seta como traço.

## 7. Logo

- "correr" (creme) sobre "sem doer" (amarelo claro no azul, noite no laranja), Sora 800, tracking -0,065em, entrelinha 0,84.
- Sempre com o balão "nem doeu!" na posição oficial (branco, texto azul, borda noite, girado -2,5°, rabinho embaixo a 46%).
- Mini logo das cenas: 23 px, centralizado no topo. Logo do fecho: 38 px.
- Animação: balão entra com overshoot (back 2.0) em 0,45 s; "correr" e "sem doer" sobem 40 px com atraso de 0,12 s e 0,24 s.

## 8. Elementos

- Cartão: branco #FFFDF8, borda noite 3 px, raio 22, sombra sólida 6x7 px noite. Padrão: x 46, largura 268.
- Painel de ilustração no cartão: raio 16, borda azul 2,5 px, fundo caixa amarela (certo) ou rosada (errado).
- Selos de certo e errado: círculo verde ou vermelho, borda noite 3 px, sombra 3x4.
- Pílulas: branco ou amarelo claro, borda noite 2,5 a 3 px, sombra 3x4.
- Balões de fala: seta curta e triangular (cerca de 13 px), balão logo acima da cabeça de quem fala ou ao lado da boca. Nada de seta longa, fina ou torta. Quando duas falas se seguem, a pergunta sai antes da resposta para os balões não se sobreporem. Balão nunca em cima de outro personagem nem do desenho explicativo: se o quadro estiver cheio, o personagem sai do quadro e o balão vai para o rodapé (pedido dele na respiração, 12/12).
- Balões pequenos, com letra menor: o balão é só complemento, porque a narração já diz o texto. Balão justo ao texto, sem sobra de espaço, e nunca dominando a tela (pedido dele no motion do calor, 12/12; no código, escala 0,8 do tamanho antigo).
- Telas reais do app: `video/app/*.mp4` e as telas do `app/index.html`, dentro de um celular simples (borda #10183A, raio 26). Mostrar a tela inteira, com os botões (ex.: Pausar e Pular trecho).
- Arquivos do app, fontes, personagens e elementos sempre tirados deste repositório.
- Desenho explicativo (ele gostou do fluxo coração, veia e músculo do roteiro 8 e pediu de novo na respiração): painel creme com o corpo em corte simples, etiquetas com linha pontilhada até a parte, caminhos que se desenham aos poucos e bolinhas correndo por eles no tempo da fala. Chapado e colorido, nunca raio-x de verdade (fundo preto com osso branco foi descartado por ele). Referência: `producao/motions/respiracao-fortao/fonte/tools/desenho.py` (pulmões que enchem, diafragma, traqueia, fluxo pelo nariz e pela boca, velocímetro, pegadas).

## 9. Movimento

- easeOutCubic nas entradas, easeInOutCubic nas transições, back (c1 = 2.0) nos pops.
- Título entra palavra por palavra (0,08 s entre palavras, sobe 12 px).
- Troca de cena: cartão sai pela esquerda e o novo entra pela direita (0,5 s), junto com a troca de fundo.
- Algo novo a cada 1 a 3 s, sempre no tempo da palavra narrada.
- Braços dos bonecos sempre saem do ombro, com cotovelo natural. Conferir quadro a quadro qualquer pose nova (um braço que saiu solto do peito foi reprovado).
- Quem está dolorido desce escada degrau por degrau, sem pulo, pé da frente primeiro, cara de dor, degraus baixos em relação à perna.

## 10. Texto e saúde (regras da Meta)

- Linguagem educativa. Não prometer cura nem resultado. "Muitas vezes", não "sempre".
- Não perguntar nem afirmar nada sobre a saúde de quem assiste ("Você tem dor no joelho?" não pode).
- Sugerir profissional quando o incômodo não passa ("Incômodo que não passa? Procure um profissional pra avaliar.").
- Sem foco em peso ou emagrecer. Humor nunca é sobre o corpo de ninguém: a piada é a falta de plano, a pressa, a compra exagerada.
- Quando o assunto é dor, pode fechar a legenda com "Conteúdo educativo. Não substitui a avaliação de um profissional de saúde."
- Checar a informação técnica em fonte confiável (ex.: Mayo Clinic, artigos no PubMed Central) e não inventar causa quando a ciência não sabe ao certo.
- Usar o que o app realmente faz no CTA (ler `app/index.html` antes de citar um recurso).

## 11. Legenda do post

- Curta, em blocos, começa com o gancho do vídeo, ensina o ponto principal, fecha com o app e uma pergunta para comentar.
- Sem travessão. Hashtags poucas e no fim, quando usar.
- Exemplos reais em `producao/motions/*/legenda.txt`.
