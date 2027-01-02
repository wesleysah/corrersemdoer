# Correr Sem Doer: contexto do projeto

Leia este arquivo inteiro antes de mexer em qualquer coisa. Ele resume tudo o que foi feito até 07/12/2026 nas conversas com o Claude (app, página de vendas, vídeos, regras de marca e decisões de negócio).

## 1. O produto

- **Correr Sem Doer:** app de treino de corrida (PWA, app web) para quem quer correr 5K sem dor no joelho. É vendido pela **Cakto** e a página de vendas fica em **corrersemdoer.com.br**.
- **Empresa:** J D T DE SA LTDA, CNPJ 28.273.051/0001-06.
- **Mascote: o Joelho.** Ele fala no ouvido durante o treino, com a voz **Luciano** do ElevenLabs (voice_id `FOhTvAmqIK234DPck9zT`).
- **Oferta:** o app traz o plano 5K, a voz do Joelho, o semáforo da dor, o fortalecimento e a evolução. Vêm junto 3 bônus:
  - técnica de corrida, o bônus mais valioso;
  - guia da primeira prova de 5K;
  - moldura para os Stories.
- **Preço:** de R$ 79 por **R$ 47** (desde 11/12/2026; de 08/12 a 11/12/2026 foi de R$ 69 por R$ 37). Pagamento único, sem mensalidade.
- **Extras vendidos dentro do app:**
  - "Do 5K aos 10K";
  - "Acesso para um amigo" / "Corra com alguém";
  - guias curtos (PR de 12/12/2026; produtos na Cakto criados em 12/12/2026: tênis 1f29b33d, comida 534a98bb, playlist 2dd4f022; o do tênis é order bump do checkout no lugar do 10K): "Seu primeiro tênis" (R$ 9,90), "Comer pra correr" (R$ 14,90) e "Playlist no ritmo" (R$ 7,90). Chaves `tenis`, `comida` e `playlist`; conteúdo em `GUIAS` e tela `T.guia` no `app/index.html`. Imagens e textos do checkout em `docs/extras/bumps/`. Um extra novo só vende com o link em `CHK` e o ID do produto em `CSD_EXTRAS_PROD`; sem isso o botão mostra "Em breve".
  - Os IDs desses produtos na Cakto estão em `CSD_EXTRAS_PROD`, em `api/_base.php`.
- **Acesso:**
  - Válido por **1 ano** a partir da compra.
  - Quem comprou até 07/12/2026 (3 compradores, sendo 1 teste) tem acesso sem prazo.
  - Isso aparece **só** nos termos e no FAQ ("Tem mensalidade?"). Não destacar em publicidade.
  - **Nunca usar "vitalício".**
- **Situação em 07/12/2026:**
  - As vendas ainda não começaram de verdade.
  - O produto está em validação: um link aberto de convite foi enviado a uns 20 profissionais e pode circular.

## 2. Regras de marca e estética (valem para tudo)

- **Fonte:** **Sora** em tudo: app, site, vídeos e cartões de preço.
- **Cores:**
  - azul `#2547B5`
  - creme `#FBF8F0`
  - laranja `#E24A15`
  - amarelo `#F6DD2B` (claro: `#FFE14A`)
  - verde `#22B35E`
  - areia `#F2E8D5`
- **Logo:**
  - "correr" em cima e "sem doer" embaixo em amarelo.
  - Sempre com o balão **"nem doeu!"** em cima, na posição oficial.
  - Só as cores mudam conforme o fundo.
- **Textos:**
  - Sempre equilibrados em **2 linhas**. Nunca uma linha só de ponta a ponta, e nunca 3 linhas quando cabe em 2.
  - Usar `<br>` ou spans com `white-space:nowrap` para travar as quebras, inclusive no iPhone.
- **Composição:**
  - Tudo **centralizado**, arejado, premium.
  - Elementos menores e mais respiro nas bordas, pouco texto, sem repetições, mais visual e movimento.
- **Vídeos de anúncio:**
  - **sem legenda**;
  - logo pequeno no topo;
  - fechamento só com a logomarca (nos motions novos, desde 10/12/2026, o fecho tem logo, tela real do app e botão pequeno: ver `docs/claude/motions.md`).
- **Público:** só mobile. A página de vendas é pensada só para celular.

## 3. Repositório e publicação

- **Repositório:** `wesleysah/corrersemdoer`, branch `main`.
- **Deploy:**
  - Cada push publica sozinho no **Hostinger** (deploy automático pelo Git).
  - O dono autoriza publicar direto no oficial.
- **CDN do Hostinger:**
  - Ligado, e pode segurar a versão antiga.
  - Depois de publicar, se a mudança não aparecer, limpe o cache pelo conector Hostinger: `hosting_cache_clear` com `domain: corrersemdoer.com.br` e `scope: all`.
- **Marcadores de versão:**
  - Atualize `/versao.txt` e `/app/versao.txt` (ex.: `date +%s`) em todo publish.
  - Para conferir, abra `https://corrersemdoer.com.br/versao.txt`.
- **`.htaccess` da raiz:**
  - manda `no-cache` em html/txt;
  - redireciona o domínio antigo `corrersemdoer.dablioagencia.com`;
  - bloqueia `api/_base.php`, scripts `.py`, arquivos `.md` e a pasta `producao/`.
- **Dados dos compradores:** ficam no servidor, **fora** do repositório, em `../../csd-dados` (lista, segredo, logs). Nunca versionar.
- **Conferência automática das vendas (28/12/2026):** `api/conferir.php` cobre o app e todos os extras de `CSD_EXTRAS_PROD`.
  - Existe porque o aviso da Cakto pode não chegar: em 26 e 27/12/2026 a proteção do Hostinger contra robôs respondeu 403 a dois avisos, e a Cakto não tenta de novo quando recebe 403.
  - Só abre pedido que está `paid` agora, nunca fecha acesso, não mexe em quem foi tirado à mão e não manda mensagem.
  - Olha os últimos 7 dias a cada rodada e todas as vendas uma vez por dia. `--ensaio` mostra sem gravar; `--tudo` confere tudo.
  - Credencial da Cakto (chave de API só com `read` e `orders`) em `csd-dados/cakto.env`. Nunca versionar nem mostrar.
  - Registro em `csd-dados/conferencia.log`; cópia da lista de antes da última abertura em `csd-dados/compradores-antes-da-conferencia.json`.
- **Extra novo:** além de `CHK` e `CSD_EXTRAS_PROD`, inclua o produto no webhook "Acesso ao app Correr Sem Doer" da Cakto. Comida, tênis e playlist ficaram fora dele até 27/12/2026, e quem comprou não recebeu.
- **Entrada pelo ícone e cópia do progresso (publicada em 31/12/2026, vale para compras a partir das 19h40):**
  - Existe porque o link da Cakto abre dentro do WhatsApp e o treino mora só no celular: uma cliente treinou uma semana no navegador e perdeu tudo.
  - `app/entrada.js` tem as telas (abrir no navegador, pôr o ícone, ajuda, computador); `app/index.php` decide quem vê; o e-mail só é pedido no ícone. Nas telas, nunca citar Safari ou Chrome. A saída "Eu já usava o app antes" saiu em 01/01/2027, a pedido do dono (`jaUsava:false`): não trazer de volta.
  - `CSD_ICONE_DESDE` em `api/_base.php` (hora de Fortaleza) liga a regra "só pelo ícone" para quem comprar dali em diante. Vazio = tudo como antes. Quem comprou antes, testador e amigo de quem comprou antes entram como sempre. Depois de ligar, não mudar a data.
  - Para liberar no navegador alguém que não consegue pôr o ícone: `"navegador": true` no registro da pessoa em `csd-dados/compradores.json`.
  - Quem tem treino guardado no aparelho nunca vê tela na frente. Nunca mudar a chave `csd_app_v1`, os cookies `csd` e `csdc` nem o `id` do manifesto (`/app/`).
  - Cópia do progresso: arquivo que fica com a pessoa, nada vai ao servidor. Campo novo em `S`? Incluir em `lerCopia()`, senão ele se perde ao trazer a cópia.
  - `/comecar/` (link da Cakto) só conta a visita e leva para `/app/`.
  - `csd-dados/entradas.log`: cada e-mail certo digitado (código do e-mail, hora, se foi pelo ícone). Serve para ver quem entrou e onde a pessoa parou.
  - Teste em https://corrersemdoer.com.br/app-teste/comecar/, com dados e nomes separados. Montar: `producao/entrada/pacote-teste.py`. Conferir: `producao/entrada/testar.mjs`. Cada envio para a main troca o site inteiro e tira `app-teste/` do ar.
- **Ferramentas:** não há minificador de JS instalado.

### Estrutura

| Caminho | O que é |
|---|---|
| `index.html` | Página de vendas (mobile) |
| `app/index.php` | Porta do app: bloqueia robôs de IA, valida convite/demonstração, login por e-mail da compra |
| `app/index.html` | O app inteiro (vanilla JS, uma página) |
| `app/manifest.php` | Manifesto do convite (ícone na tela inicial já abre com convite) |
| `api/_base.php` | Constantes e funções: convite, demo, cookies, lista de compradores, extras |
| `api/cakto.php` | Webhook da Cakto: compra libera, reembolso/chargeback tira |
| `api/liberar.php` | Liberação manual (cortesia/teste) com chave |
| `api/conferir.php` | Conferência automática (agendador, a cada 5 min): vendas pagas na Cakto x liberados; só abre o que falta |
| `api/status.php` | Diagnóstico de acesso |
| `api/uso.php` | Contador anônimo da demonstração e painel (`?k=CHAVE`) |
| `api/amigo.php` | Extra "Corra com alguém": libera o app para 1 e-mail de amigo |
| `comecar/` (`gen_comecar.py`) | Página pós-compra (como instalar o app) |
| `termos/`, `privacidade/`, `reembolso/` (`gen_legais.py`) | Páginas legais. Edite o `.py` e o `.html` juntos |
| `video/app/`, `video/tec/`, `video/joelho-explica.mp4` | Vídeos usados no site e no app |
| `robots.txt` | Bloqueia robôs de IA e `/app/`, `/api/` |
| `producao/` | Scripts e áudios usados para gerar os vídeos (bloqueado na web) |

## 4. O app: como funciona e o que já foi resolvido

- **Acesso:**
  - Por cookie do e-mail da compra (`csd`).
  - Ou pelo link de convite `/app/?convite=CODIGO`, que guarda o cookie `csdc` e entra sem login. O código está só em hash (`CSD_CONVITE_HASH`).
  - `csd_entrega_app` injeta `window.CSD_EXTRAS`, que inclui `ref`, o código de quem indica.
- **Bloqueio de IA:**
  - `csd_robo_ia()` em `api/_base.php` detecta ChatGPT, Claude, Perplexity, Manus, curl, headless etc. pelo user-agent e responde 403 com a tela "Conteúdo protegido".
  - Não pega agentes que usam um Chrome real, nem prints.
- **Fim da demonstração (LIGADO em 10/12/2026: `CSD_DEMO_FIM = '2027-01-01'`, o convite vale até 31/12/2026 inclusive; `CSD_DEMO_LINK` = checkout da Cakto `pay.cakto.com.br/yxjvbna` com `utm_source=demo`. A tela tem o link "Já comprei: entrar com o e-mail" → `/app/?entrar=1`, que pula o bloqueio e mostra o login):**
  - Para ligar, preencha `CSD_DEMO_FIM` em `api/_base.php` com `'AAAA-MM-DD'` (meia-noite de Fortaleza).
  - A partir dessa data, quem entra pelo convite vê "Sua demonstração terminou" e o botão "Quero o meu", que leva a `CSD_DEMO_LINK` (página de vendas com `utm_source=demo`; pode virar o link do checkout).
  - Quem tem cookie de compra continua entrando.
  - O dono pensa em encerrar a demo depois de 1 a 2 meses, a partir de dez/2026. Ele ainda vai decidir a data e o destino do botão.
- **Contador da demonstração:**
  - Só conta quem entra pelo link de convite e não é comprador. `app/index.php` injeta `window.CSD_DEMO=1` e o app envia `abre`, `vivo` (a cada 60 s com a tela visível) e `treino` (treino concluído) para `api/uso.php`.
  - Cada celular é um id aleatório no `localStorage` (`csd_uso_id`), sem nome nem e-mail. Os dados ficam em `csd-dados/uso.json`.
  - Painel: `/api/uso.php?k=CHAVE`. Só o hash da chave está no código (`CSD_PAINEL_HASH` e, desde 10/12/2026, `CSD_PAINEL_HASH2`); o dono tem o link. Contagem iniciada em 07/12/2026.
  - Desde 10/12/2026: cada dia guarda aberturas, minutos (pings `vivo`), corridas e fortalecimentos; o aparelho guarda `os` (pelo user-agent) e `inst` (app aberto pela tela inicial, enviado pelo app como `s=1`). No painel, tocar numa barra mostra o detalhe do dia (celulares, novos, voltaram e os contadores). Dias anteriores a 10/12 só têm presença.
  - A política de privacidade menciona essa contagem anônima.
- **Direitos:**
  - "© 2026 Correr Sem Doer. Todos os direitos reservados." aparece no rodapé do app, do site e das telas de bloqueio.
  - Há um comentário de copyright no topo do script.
  - A cláusula 8 dos termos proíbe cópia, engenharia reversa e obras derivadas, inclusive com IA.
- **iPhone com a tela bloqueada:**
  - O iOS suspende JS e áudio, então a voz parava. Solução: **modo bolso**.
    - Botão branco "Escurecer tela" no treino.
    - Tela preta com wake lock e um vídeo mudo de fallback para manter a tela acesa.
    - Toques ignorados; segurar para voltar.
  - Funções: `entraBolso`, `saiBolso`, `armaBolso`, `acorda`, `dorme`, `NS_SRC`.
  - O fortalecimento **não** usa modo bolso (`PL.tipo==='forca'`).
  - O Android tem limitação parecida depois de uns 5 minutos, e o modo bolso cobre.
- **Volume:** voz e bips passam por `saida()`, com ganho de 2.3 seguido de compressor limitador. O pico do bip é 0.5.
- **Navegação:**
  - Cada tela entra no histórico (`go()` faz `pushState`).
  - O gesto de voltar do iPhone chama `voltaUnico()`, com dedupe de 900 ms.
  - Isso evita voltar duas telas ou cair na tela "Hoje".
- **Aba Técnica:** vídeos errado x certo com a voz do Joelho, em `video/tec/ID.mp4?v=2` (fundo creme, sem moldura), com botão de play e o texto mantido.
- **Indique um amigo:**
  - Cartão grande igual ao do treino, primeiro em Extras e terceiro em Hoje.
  - O amigo ganha **15% de desconto**: R$ 39,95 em vez de R$ 47.
  - A mensagem pronta leva o link com `utm_source=convite&utm_medium=app&utm_campaign=indique&utm_content=<ref>`.
  - **PENDENTE:** o dono vai criar a oferta de R$ 39,95 na Cakto e mandar o link. Preencha `CONVITE.link` em `app/index.html` (por volta da linha 420); hoje o botão está inativo.
  - O desconto fica **só dentro do app**, nunca no site, para o tráfego pago não comprar barato.
  - Sugestão já dada: deixar essa oferta fora do checkout padrão. Também foi pensado um order bump de R$ 20.
- **Primeiro acesso (onboarding):**
  - Tudo centralizado (`body[data-tela="ob"]`) e a boas-vindas cabe na tela com o botão visível.
  - PAR-Q com 7 perguntas curtas, texto em cima e Sim/Não embaixo.
- **Rodapé:** "© 2026 Correr Sem Doer. Todos os direitos reservados. / Este app não substitui avaliação médica." Não usar "versão de teste" nem "Plano em revisão por profissional".
- **Outros recursos já feitos:**
  - Jornada (estrada com marcos).
  - Evolução com anel e gráfico.
  - Stories com moldura e balão "Nem doeu!".
  - Aviso da chave de silencioso do iPhone.
  - Exercício avulso.

## 5. Página de vendas (index.html)

- **Topo:** logo oficial com o balão, iPhone animado e botão na base da tela.
- **Seções:**
  - telas reais do app;
  - vídeo do Joelho dentro do iPhone;
  - pilha de cards arrastável;
  - semáforo com celulares pulsando.
- **Bônus:** técnica em destaque, com 6 comparações certo x errado.
- **Oferta:**
  - selo "Por tempo limitado" em 2 linhas, sem data (desde 01/01/2027; de 28/12 a 31/12/2026 foi "Só até a virada do ano");
  - de R$ 79 por R$ 47;
  - "Pagamento único, sem mensalidade";
  - bloco de preço com bastante respiro e o 47 grande;
  - itens da lista travados em 2 linhas.
- **Checkout:** a página repassa as UTMs do anúncio para o checkout da Cakto. O pixel da Meta está configurado (InitiateCheckout no clique para a Cakto, valor 47).
- **Mudanças de 10/12/2026 (conversão site → checkout):**
  - Os três botões de compra (topo, vídeo e fim da página) levam direto ao checkout da Cakto; antes desciam até a oferta.
  - Preço no topo, logo abaixo do botão: "R$ 79 por R$ 47" e "Pagamento único, sem mensalidade" (`.hero-preco`).
  - Barra fixa de compra no rodapé do celular (`#barraCompra`), sempre visível (o dono pediu fixa, sem sumir ao rolar). Um espaço azul (`.barra-espaco`) no fim da página evita que o rodapé fique escondido.
  - `viewport-fit=cover` para a barra respeitar a área segura do iPhone.

## 6. Vídeos (tudo em `producao/`)

**Pipeline:**
- HTML/CSS animado.
- Captura de frames com Playwright (Chrome em `/usr/bin/google-chrome`).
- `ffmpeg` (H.264, 30 fps).
- Narração do Joelho no ElevenLabs: flow `JiDtqb9uFePW65oOrsFj`, voz Luciano. O dono baixa os áudios e manda.
- Efeitos sonoros e fechamento também do ElevenLabs.

**Vídeos finais (`producao/videos/`):**
- `correr-sem-doer-video-1.mp4` e `correr-sem-doer-video-2-preco.mp4`: anúncios motion mostrando o app por dentro num iPhone, com narração. O 2 termina no cartão de preço.
- `correr-sem-doer-video-2-preco-37.mp4` (75 s, cartão "De R$ 69 por R$ 37" e fala nova do preço, 08/12/2026) e `correr-sem-doer-video-1-v4.mp4` (70 s, sem preço, fecha com "Toca no botão aqui embaixo e começa hoje"): versões de 08/12/2026 com as telas do app atual.
  - Modo bolso: a tela escurece sozinha (sem toque) e o tempo segue na tela preta, com a fala "E a tela escurece sozinha, mostrando o tempo, enquanto eu falo no seu ouvido. Pode guardar no bolso."
  - Fortalecimento com o bonequinho fazendo agachamento e ponte de glúteo.
  - Técnica em velocidade normal (o dono reprovou a versão acelerada): pisada e passada, errado e depois certo, com a câmera aproximando no vídeo. Falas, sem pausa longa: "E eu te ensino a pisar certo, pra correr leve sem forçar o joelho", "Pisada leve, sem bater o pé no chão", "E passo curto, com o pé pousando embaixo do corpo" e "Viu a diferença?".
  - Pausa antes do preço encurtada (0,9 s).
  - Scripts: `producao/anim/cap_mov3.py` (captura), `cenas4.py`, `render4.py`, `audio4.py`; falas em `producao/anim/voz3/`.
- `correr-sem-doer-stories-60s-37.mp4` (59 s, para Stories, que cortam em 60 s): igual à versão com preço de R$ 37, sem a cena Evolução/Stories e sem a passada (técnica só com a pisada), acelerada 2,2%. Scripts `cenas5.py`, `render5.py`, `audio5.py`.
- `tecnica-joelho-reels.mp4`: Reels do bônus de técnica, **aprovado**. Detalhes:
  - Vertical 1080×1920, fundo alternando azul e laranja (azul predominante), logo pequeno no topo.
  - Quadros com 2 bonequinhos lado a lado, errado x certo, com explicação de 2 linhas embaixo. Os quadros pulsam de leve.
  - Narração pausada, com efeitos "tadã".
  - Fechamento só com a logomarca e o selo "bônus" (ele diz "eu te ensino tudo isso lá no app, e é só um bônus").
  - Gemido inicial trocado por um mais sutil.
- `tecnica-joelho-reels-v2.mp4` (88 s, 08/12/2026): errado na tela por pelo menos 3 s e certo por 3,4 s, bonequinhos com passada 25% mais calma (durações das animações SVG × 1,25 em `gera.py`), gemido do início a 35% do volume (`tempo.py`). Passa de 60 s, então não serve para Stories.
- `tecnica-stories-joelho-v4-final5s.mp4` (64,6 s): igual à v4 com o fechamento 5 s mais longo (passa de 60 s; nos Stories orgânicos o final é cortado). `som3.py` está com cauda de 14,8 s; para a de 59,6 s use 9,8.
- `tecnica-stories-joelho-v4.mp4` (59,6 s, Stories, 08/12/2026): título de abertura em 3 linhas ("Ninguém / te ensinou / a correr."), "Ritmo / dos passos" em 2 linhas, começa direto na fala (sem gemidos) e fecha com a logo, "Do zero aos 5K, / sem dor no joelho." e o botão "Começar hoje →", com fade no som. Base da v3: motion da técnica em círculo (`producao/mot/`), fundo laranja o vídeo todo. Narração nova das 6 dicas (`aud/dicas.mp3`, 10% mais rápida), cada uma com nome, errado e o porquê, e o certo ("Passada. Passo longo, com o pé lá na frente, freia a corrida e pesa no joelho. O certo é passo curto, com o pé embaixo do corpo." etc.). Começa no 3º gemido (os 2 primeiros saíram). Celular do final com a tela inicial atual (`hoje-hero.webp`, bonequinho no cartão). Selo BÔNUS maior, entre a logo e os cartões. Scripts: `dicas_tempo.py` (calcula os tempos e grava `dicas.json`), `grava4.py`, `som3.py`.
- `tecnica-feed.mp4` e `topo-pagina-animado.mp4`: versões de apoio (feed e topo da página).
- Os clipes errado x certo da aba Técnica do app estão em `video/tec/`.

**Scripts:**
- `producao/mot2/`: Reels da técnica.
  - `gera.py` gera os frames; `grava.py` grava, com as variáveis `FAIXA`, `OUTDIR` e `FUNDO`.
  - `tempo.py` + `tempo.json` dão a marcação de tempo; `som.py` e `musica.py` fazem a mixagem.
  - Os áudios estão em `mot2/aud/`.
- `producao/mot/`: versão anterior.
- `producao/anim/`: anúncios motion do app (cenas, captura, áudio).
- `producao/tec/`: clipes da aba Técnica.
- `producao/ob/`: página de vendas e onboarding.
- `producao/sb/`: storyboards.
- `producao/trk/`: rastreio de movimento.
- `producao/tools/`: utilitários.
- `producao/vozes/`: narrações.

**Atenção aos scripts:** eles foram escritos para o ambiente da sessão (`/home/claude/...`), então ajuste os caminhos antes de rodar. Os frames (centenas de MB) não foram versionados.

## 7. Pendências e cuidados

1. **Link da oferta de R$ 39,95 (Indique um amigo):** quando o dono mandar, preencha `CONVITE.link` e publique.
2. **Fim da demonstração:** ligado para 01/01/2027 00:00 (Fortaleza), com o botão indo direto ao checkout.
3. **Termos de 1 ano:** recomendado deixar isso claro também na descrição do checkout da Cakto (CDC).
4. **Convite:** o código de convite libera o app sem login e já circulou. Se precisar cortar antes, troque o `CSD_CONVITE_HASH` ou ligue a data da demo.
5. **Depois de cada publish:** confira o `versao.txt` e limpe o cache do Hostinger se precisar.

## 8. Como o dono gosta de trabalhar

- **Idioma e tom:** português, direto, objetivo, sem elogios nem enrolação. Aponte erros com honestidade.
- **Publicação:** ele aprova publicar direto. Testa no próprio iPhone e manda prints.
- **Ao mudar layout:** respeite as regras da seção 2 (2 linhas, centralizado, respiro, Sora).

## 9. Motions, personagens e preferências (atualizado em 12/12/2026)

Antes de criar ou mexer em qualquer motion, vídeo, Reels, Stories ou peça com texto, leia os guias em `docs/claude/`:

| Arquivo | O que tem |
|---|---|
| [docs/claude/motions.md](docs/claude/motions.md) | Regras visuais: formato, respiro, centralização, fecho com CTA, cores, fonte, logo, elementos, movimento e regras de saúde da Meta |
| [docs/claude/padrao-motions.md](docs/claude/padrao-motions.md) | Padrão de motion aprovado pelo Wesley em 17/12/2026: inegociáveis (respiro, sincronia fala e cena, personagem protagonista, voz V4, SFX e trilha) e padrão flexível (medidas, caixinhas coloridas, paletas). Não é regra absoluta, é o ponto de partida |
| [docs/claude/personagens-e-vozes.md](docs/claude/personagens-e-vozes.md) | Sonhador, Corredor, Maratonista, maratonista fortão e Joelho; papel de cada um; vozes do ElevenLabs |
| [docs/claude/fluxo-de-producao.md](docs/claude/fluxo-de-producao.md) | Do roteiro ao MP4: aprovação, voz, pasta do Drive, scripts de render e de som, áudio sem eco, entrega |
| [docs/claude/motions-feitos.md](docs/claude/motions-feitos.md) | Os 17 motions feitos, com tema, paleta e duração; paletas aprovadas e reprovadas; desempenho no Instagram; temas que viralizam |
| [docs/claude/preferencias.md](docs/claude/preferencias.md) | Como o Wesley gosta de trabalhar: escrita, qualidade, aprovação e análise de Meta Ads |

- Fontes dos motions (scripts, marcas de tempo, legendas): `producao/motions/<nome>/`. Os MP4, MP3 e capas não ficam no repositório.
- O resumo das regras que mais pesam:
  - O personagem de laranja se chama **Sonhador**, nunca "cheinho". Ele é o que não sabe nada; o de amarelo é o sabichão.
  - Todo motion fecha com CTA suave do app, tela real do app e botão pequeno. Nunca o selo "@corrersemdoer".
  - Conjunto da tela centralizado na altura do Reels, texto nunca de ponta a ponta, cores chapadas com contraste e variadas no feed.
  - Mostrar o roteiro e esperar o sim dele antes de gerar voz (gasta créditos).
  - Nunca usar travessão nem emoji nas respostas para ele.

