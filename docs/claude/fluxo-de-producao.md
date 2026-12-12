# Fluxo de produção de um motion

Do pedido ao MP4, como foi feito nos 17 motions de dezembro de 2026. As fontes de cada um estão em `producao/motions/<nome>/fonte/`.

## 1. Roteiro primeiro, voz depois

1. Ler o roteiro (os 10 primeiros vieram de um PDF de roteiros dele) ou propor um, com humor e no padrão de [motions.md](motions.md).
2. Conferir no `app/index.html` o que o app faz de verdade (falas do Joelho, telas, plano por semana) antes de citar no CTA.
3. Checar a informação técnica em fonte confiável e as regras de saúde da Meta.
4. Mostrar o roteiro inteiro, com as vozes de cada fala, a paleta proposta e a estimativa de créditos. **Gerar a voz só depois do sim dele**: cada geração gasta créditos do ElevenLabs (de 250 a 600 por motion).

## 2. Voz no ElevenLabs

- Conector do ElevenLabs, modelo `eleven_v4`, vozes em [personagens-e-vozes.md](personagens-e-vozes.md).
- Antes de gerar, conferir o saldo ou usar a estimativa (os créditos renovam todo dia 22; já faltou crédito no meio de um motion).
- Gerar **uma vez só**, 1 take. Nunca repetir a chamada para tentar de novo: cobra de novo.
- Ele prefere um áudio só com narração e CTA juntos, para baixar uma vez. Em diálogo, um nó por personagem.
- Renomear os nós do flow para ele não baixar o errado: "USAR ESTE ..." e "ANTIGO, não usar". Se um nó não aparece para ele, separar o áudio num flow próprio sem gerar de novo.
- Marcas de tempo das palavras: transcrição do próprio ElevenLabs (Scribe, sem custo de crédito) do áudio gerado, gravada em `marcas.json` ou nos `vozes/*.json`.

## 3. Arquivos que ele salva no Drive

- O download direto do áudio do ElevenLabs costuma ser bloqueado no ambiente do Claude. Então ele baixa o MP3 e salva no Google Drive, na pasta **duet**, dentro da pasta **DÁBLIO** ("pra não ficar tudo solto"). O Claude lê de lá pelo conector do Drive.
- Vale para tudo que ele manda para o Claude: MP3 de voz, vídeos de referência.
- O conector do Drive não baixa arquivo acima de cerca de 10 MB; para vídeo de referência, pedir uma versão menor.

## 4. Imagem: SVG por quadro, sem navegador

- `render.py`: monta cada quadro como SVG, a partir do tempo `t` (cenas, cartões, textos, personagens).
- `base.py`, `pecas.py`, `props.py`: bonecos, peças e acessórios (fones, notinhas, etiqueta, medalhas, celular).
- `lib.py`: paleta, fundos, logo, cartões, pílulas, texto.
- `smil.py`: congela as animações SVG da `ART` do app num instante.
- `tl.py`: linha do tempo das falas em diálogo (cada trecho de áudio entra num tempo do vídeo) e o envelope da boca de cada personagem pelo volume.
- `sheet.py` e `prev.py`: folhas de quadros e prévias para conferir antes de gravar.
- `mede.py`: mede as margens de cima, de baixo e das laterais por varredura de pixels.
- `grava.py`: rasteriza com `resvg_py` (fontes Sora em TTF, sem fontes do sistema) e grava com ffmpeg (libx264, crf 17, yuv420p, AAC 192k, faststart).
- `capa.py`: capa do post.

## 5. Som

- `som.py`: voz + efeitos + trilha.
  - Efeitos de `producao/mot2/aud/` (whoosh, pop, selo, certo, erro) e sintetizados (mola, batida, brilho, boing, tilintar de medalha).
  - Trilha `musica.py` "calma" (`producao/mot2/`), abaixando sob a voz.
  - Mix: voz 1,0, efeitos 0,55, trilha 0,12 a 0,15. Master em -14 LUFS e -1 dBTP, fade-out de 0,8 s.
- **Sem eco** (ele reclamou de eco em 12/12): as vozes do ElevenLabs vêm com cauda de sala. Passar `dereverb.py` (gera as vozes secas), filtrar abaixo de 80 Hz e baixar 2,5 dB em 320 Hz (a região que embola a sala), não deixar o compressor subir a cauda e cortar os efeitos curtos (pop em 0,2 s, certo e erro em 0,45 s). Referência: `producao/motions/inclina-mas-nao-deita/fonte/tools/`.
- A Zel (Sonhador) vem com eco forte, "falando dentro de uma garrafa" (reclamou duas vezes). Ele escolheu manter a voz e tirar o eco: `dereverb.py` com t60 0,55 e força 1,45, depois highpass 90 Hz, -4,5 dB em 480 Hz, -1,5 dB em 1 kHz e +2 dB em 3,2 kHz. Ver `producao/motions/correr-no-calor/fonte/`.
- Bip da batida de cadência igual ao do app: seno 1400 Hz, curto, no bpm escolhido.

## 6. Kit para começar um motion novo

- Copiar a pasta de fonte mais recente e completa: `producao/motions/respiracao-fortao/fonte/tools/` (Fortão e Sonhador em diálogo, desenhos do caminho do ar, dereverb), `producao/motions/inclina-mas-nao-deita/fonte/tools/` ou `producao/motions/novela-42k/fonte/tools/`.
- Os scripts têm caminhos fixos do ambiente em que foram feitos (`/home/user/<pasta>/tools`, fontes em `/home/user/fonts`, repositório em `/home/claude/wesleysah/corrersemdoer`). Ajustar antes de rodar.
- Recriar o `ART.json` a partir do objeto `ART` do `app/index.html` (é a arte oficial; não desenhar personagem novo sem pedido).
- Dependências: Python 3 com numpy e `resvg_py`, ffmpeg, fontes Sora estáticas do Google Fonts.
- Sem as Sora estáticas, dá para usar a Sora variável (`sora-var.ttf`): o resvg escolhe o peso sozinho, e o `lib.font()` do `respiracao-fortao` mede o texto com o PIL usando `set_variation_by_axes` no peso pedido.
- Para refazer o "Inclinar o corpo", por exemplo: copiar `fonte/tools` para a pasta de trabalho, pôr os MP3 no lugar e rodar `python3 tl.py 52.5 && python3 som.py && python3 grava.py saida.mp4`.

## 7. Entrega

- Conferir quadro a quadro (margens, centralização, braços, balões, contraste) e o áudio (LUFS, eco, sincronia).
- Entregar o MP4, a capa e a legenda. Ajustes saem do `render.py` ou do `som.py`; voz nova só com o sim dele.
- Nada é publicado sem ele pedir. Ele publica no Instagram e manda print dos números.
- Registrar o motion e a paleta em [motions-feitos.md](motions-feitos.md).
- Os MP4 e as capas não ficam no repositório (pesados). Ficam na pasta de arquivos do projeto no Claude e no Drive dele.
