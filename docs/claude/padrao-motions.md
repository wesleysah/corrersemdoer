# Padrão de motions aprovado em 17/12/2026

Este documento guarda o padrão que o Wesley aprovou em 17/12/2026, depois de quatro rodadas de correção nos três motions de venda de janeiro (joelho reclama, técnica 6 ajustes e joelho e quadril, postados como reels no @corrersemdoer no mesmo dia). Para ele, o resultado ficou perfeito. A ideia é quem for animar (Claude, Muse ou qualquer outra ferramenta) manter a mesma sintonia sem precisar redescobrir tudo a cada vídeo.

**Não é regra absoluta.** É um ponto de partida que agrega valor: o padrão existe para o motion nascer certo, não para engessar a criação. Por isso o documento tem dois níveis:

1. **Inegociáveis**: quebrar só com motivo forte e consciente. São as coisas que, quando faltaram, fizeram o Wesley reprovar o vídeo.
2. **Padrão flexível**: medidas, cores e escolhas que funcionaram. Comece por aqui e varie com intenção quando a cena pedir.

Leia junto: [motions.md](motions.md) (regras visuais gerais), [personagens-e-vozes.md](personagens-e-vozes.md) (elenco e vozes) e [fluxo-de-producao.md](fluxo-de-producao.md) (do roteiro ao MP4). Se algo aqui conflitar com guia mais antigo, vale este, que é mais recente.

## 1. Inegociáveis

### Respiro, margens e safe areas

- Nada encostando nas laterais, nada estourando na tela. Margem lateral generosa, conteúdo-chave nos 60% centrais da altura, longe da interface da plataforma (topo: barra de progresso dos stories e nome; base: legenda e botão).
- Logo pequeno nas cenas, fora da zona da barra de progresso. Logo grande no topo foi reprovação explícita.
- Bloco da cena centralizado na altura, com a sobra de cima parecida com a de baixo. Fundo chapado sobrando é design, não falta de elemento.
- Elementos em tamanho contido: boneco grande, texto batendo nas bordas e caixa ocupando a tela inteira são reprovação.

### Sincronia fala e cena, palavra a palavra

- Cada cena e cada elemento visual entra no segundo em que a voz diz aquilo. Usar os timestamps da voz gerada; na falta, proporcionalidade de palavras do roteiro.
- Áudio falando uma coisa e tela mostrando outra é reprovação. Conferir a sincronia antes de entregar, não só o visual.
- Algo novo acontece a cada 1 a 3 segundos, acompanhando a narração. É isso que segura a pessoa até pelo menos a metade do vídeo, idealmente até o fim.

### Personagem protagonista, texto é apoio

- O personagem conduz a cena; o texto só apoia. Como já tem voz narrando, a tela não repete a fala escrita. Ilustrar é melhor que legendar.
- Direção de cinema: encenar o que a voz fala. Voz fala do joelho, destaque visual no joelho do personagem; fala do quadril, destaque no quadril; fala "rápido demais", personagem correndo rápido demais e sendo freado; fala do semáforo, as cores acendem em sequência.
- História entendível no mudo: muita gente assiste sem som. Gancho visual nos primeiros 2 a 3 segundos, progressão (entra, interage, resolve) e fechamento com a oferta encenada.
- Título não repete o que a caixinha de apoio diz. Um texto por ideia, sem duplicar.

### Movimento de corpo real

- Nada de boneco estático deslizando pela tela. Personagem entra correndo ou andando, com ciclo de pernas e braços, balanço de corpo e squash/stretch leve; sai em movimento.
- Parado em cena é idle vivo: respiração, balanço sutil, micro-reação. Congelado é reprovação.
- Usar os movimentos que já existem no app antes de inventar: biblioteca ART em `app/index.html` (aba Técnica com certo e errado de cada ajuste, aba Fortalecimento com os exercícios, corrida e caminhada do programa), `video/tec/`, `video/app/` e os kits em `producao/motions/`. Só criar pose nova se não existir, seguindo o mesmo sistema.
- Personagens interagem: quem guia olha e gesticula para o outro, quem recebe reage. Nenhum personagem na frente do outro tampando a cena.

### Voz, CTA e promessas do produto

- Vozes do ElevenLabs **sempre no modelo V4**. Nunca gerar voz de motion em outro modelo.
- CTA falado de anúncio de tráfego: **"Clica no link e começa pela semana 1"**. Nunca "link na bio" em anúncio; link na bio é só para post orgânico.
- Promessas do produto sempre fiéis: do zero aos 5K em 14 semanas, começando com 1 minuto correndo e 2 andando; Joelho é a voz do app no ouvido e pergunta da dor depois do treino, com o semáforo verde (continua), amarelo (alivia), vermelho (pausa e procura um profissional); fortalecimento em casa 2x por semana, uns 10 minutos; pagamento único, sem mensalidade, 7 dias de garantia. Sem promessa de cura ou de resultado garantido.
- Tempo não é problema: a duração é livre para a pessoa compreender. Melhor um vídeo mais longo e claro (o de técnica ficou com 47,7s demonstrando 3 ajustes com calma) do que correr e ninguém entender.

### Som: SFX e trilha suave abaixo da voz

- Todo motion leva efeitos sonoros sincronizados com a cena: whoosh nas entradas, pop nas caixinhas, certo e erro no certo x errado, selo no fechamento, impacto leve no destaque de dor. Motion só com voz fica mudo. Fonte primária: `producao/mot2/aud/` e `producao/mot/aud/`; completar com ElevenLabs quando faltar.
- Trilha suave de fundo obrigatória: instrumental leve, sem voz, bem abaixo da narração, com fade in e fade out e ducking (a trilha abaixa quando a voz fala). **Variar a trilha a cada motion ou lote**; não repetir sempre a mesma.
- SFX e trilha nunca cobrem a voz. Mixagem e LUFS conforme [fluxo-de-producao.md](fluxo-de-producao.md).

### Contraste de botão

- Botão nunca da mesma cor ou família do fundo. Fundo azul com botão azul é reprovação: sobre azul, CTA laranja #E24A15 com texto branco. Vale para botão, pill de CTA e qualquer elemento clicável encenado, em qualquer paleta.

## 2. Padrão flexível (ponto de partida)

Medidas em layout 360x640, renderizado em escala 3 para 1080x1920, 30 fps. Multiplique por 3 para o tamanho final.

### Diagramação de referência

- Margem lateral mínima de 56 (168 px no 1080); conteúdo entre x=56 e x=304. Linha de título com no máximo 230 de largura.
- Logo das cenas em fonte 16 a 18, começando por volta de y=72 (fora da barra de progresso); logo do fecho em fonte 28 a 32. Balão "nem doeu!" na posição oficial.
- Título em Sora 800, fonte 26 a 28, entrelinha 1.08, tracking -0.045em, quebrado por sentido em 2 linhas com a mancha equilibrada. Palavra-chave em cor de destaque (amarelo claro #FFE14A no fundo escuro, laranja #E24A15 no fundo claro).
- Texto de caixinha em fonte 13.5 a 15, peso 700/800; apoio em 11.5 a 12.5, peso 600; pill em 12.5 a 13.5, peso 800.
- Personagem com altura máxima de 150 em cena (em dupla, cada um até 130). Palco redondo com raio de 72 a 82, personagem dentro com respiro.
- Distância mínima entre elementos de 14; entre título e conteúdo de 22 a 28; entre caixinhas de 10 a 12.
- Máximo de texto por cena: título curto (até 7 palavras) mais até 5 caixinhas curtas (até 6 palavras cada) mais 1 pill. Se precisar de mais texto, é outra cena.

### Caixinhas coloridas no lugar da caixa branca

- O padrão antigo (caixa branca grande única com texto azul dentro) saiu. No lugar: várias caixinhas menores, cada uma com uma cor da paleta oficial (amarelo claro #FFE14A, creme #FBF8F0, lavanda #BFD3FF, rosa #FF8FA3, areia #F2E8D5, céu #8CCBEF, caixa amarela #FFF3C4, caixa rosada #FFE3D6; verde #22B35E e vermelho #EE3B2E só com significado de certo/errado ou semáforo), texto noite/azul dentro.
- Caixinha com altura de 42 a 52, raio de 14 a 16, borda noite de 2.5, sombra sólida de 4x5, largura justa ao texto com larguras variadas entre itens. A variação de largura e cor é o design.
- Pilha centralizada, com deslocamentos laterais alternados sutis para dar ritmo, sem sair da margem.
- Uma ideia por caixinha: oferta em 3 caixinhas (plano, pagamento único, garantia); semáforo em 3 caixinhas nas cores dele; lista grande vira grade de caixinhas, nunca lista corrida dentro de caixa única.
- Paletas de fundo podem variar por vídeo (laranja x azul, lavanda x azul royal, areia x azul foram as dos três aprovados), conferindo sempre o contraste figura e fundo e sem repetir a paleta do motion anterior no feed.

### Movimento moderno, sem fade seco

- Entradas com spring físico: o elemento sobe, passa um pouco do ponto e assenta com momentum. Saídas acelerando, rápidas e sem drama. Fade puro como recurso principal, não.
- Caixinhas sobem de baixo para cima em sequência (stagger de 0,16 a 0,22s entre elas), com leve rotação inicial que assenta em 0 grau.
- Tipografia cinética: título entra palavra por palavra e a palavra-chave ganha uma animação expressiva sincronizada com a fala (escala com overshoot ou leve rotação que assenta). Duas ou três animações tipográficas por frase, nunca mais.
- Morphing quando fizer sentido: a pill vira o botão do fecho, a caixinha de "corre" vira barra, o círculo do palco vira o círculo da troca de fundo. Pelo menos um morph por vídeo é um bom alvo.
- Tela do app como card animado, subindo com spring e assentando **inclinada em cerca de -6 graus** no fecho (não reta, em pé): encaixa melhor na tela e abre espaço para a caixa ou botão de baixo.
- Durações de referência: micro (pill, selo, palavra) de 0,32 a 0,45s; elemento (caixinha, personagem, card do app) de 0,5 a 0,65s; transição de cena de 0,55 a 0,7s.
- Número de ajustes demonstrados por vídeo é flexível: demonstrar menos ajustes com tempo e movimento real vale mais que listar muitos correndo (o vídeo de técnica aprovado demonstra 3).

## 3. Checklist antes de entregar

1. Folha de quadros de cada vídeo conferida visualmente, cena a cena: margens, respiro, safe areas, logo fora da zona da barra de progresso.
2. Sincronia conferida: cada elemento entra quando a voz fala dele; título sem repetir caixinha.
3. Personagem protagonista com movimento de corpo, interagindo, sem tampar o outro; história entendível no mudo.
4. Voz V4, CTA de tráfego certo, promessas do produto fiéis.
5. SFX audíveis e sincronizados, trilha suave abaixo da voz com ducking, trilha diferente da do lote anterior.
6. Botão com contraste contra o fundo; tela do app inclinada no fecho.
7. Nada de caixa branca grande única; texto por cena dentro do limite.

## 4. Referência aprovada

Os três motions que fecharam este padrão, candidatos a criativos de venda de janeiro de 2027, postados como reels no @corrersemdoer em 17/12/2026 para acompanhar o alcance orgânico antes do teste pago:

1. Joelho reclama (34,1s): Joelho protagonista, paleta laranja x azul.
2. Técnica 6 ajustes (47,7s): demonstra 3 ajustes com certo x errado dos movimentos reais da aba Técnica.
3. Joelho e quadril (27,8s): Maratonista em dupla com o Sonhador, exercícios da aba Fortalecimento.

Quando um motion novo ficar melhor que este padrão, atualizar este documento com a data e o motivo, em vez de deixar o padrão envelhecer em silêncio.
