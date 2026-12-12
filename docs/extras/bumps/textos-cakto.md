# Order bumps novos: textos para a Cakto

Nada disso está cadastrado. Entra na Cakto só depois do sim do Wesley.
Imagens quadradas (1080 x 1080) nesta mesma pasta. Fonte das imagens em `fonte/capas.py`.

## 1. Guia do primeiro tênis (R$ 9,90)
- Título: Não gaste R$ 899 no primeiro tênis
- Descrição: Qual tênis comprar pra começar a correr, o que é só marketing e o checklist pra levar na loja. Libera dentro do app, na aba Extras.
- Botão (CTA): Sim, quero o guia do tênis
- Resumo do pedido: Guia do primeiro tênis
- Imagem: bump-tenis.png

## 2. Alimentação do corredor iniciante (R$ 14,90)
- Título: Coma certo pra correr com energia
- Descrição: O que comer antes e depois do treino e como montar o prato do dia a dia pra emagrecer sem passar fome. Sem dieta maluca. Libera dentro do app, na aba Extras.
- Botão (CTA): Sim, quero o guia da comida
- Resumo do pedido: Guia de alimentação do corredor
- Imagem: bump-comida.png

## 3. Playlist de cadência (R$ 7,90)
- Título: Corra no ritmo da música certa
- Descrição: A batida (BPM, batidas por minuto) certa pra cada fase do plano, com exemplos e o passo a passo pra montar a sua no seu app de música. Libera dentro do app, na aba Extras.
- Botão (CTA): Sim, quero o guia da playlist
- Resumo do pedido: Guia da playlist de cadência
- Imagem: bump-playlist.png

## Para ligar depois do sim
1. Criar os 3 produtos na Cakto e anotar o ID de cada um.
2. Pôr os IDs em `CSD_EXTRAS_PROD` (`api/_base.php`) e os links de compra em `CHK` (`app/index.html`).
3. Trocar o bump do 10K pelo do tênis no checkout e somar os bumps escolhidos.
4. Mesclar o PR (o merge publica na Hostinger).

## BPM conferidos (karaoke-version.com, 12/12/2026)
Uptown Funk 115; Mr. Brightside cerca de 148 (variável); Shake It Off 160; Lose Yourself cerca de 86 (dobrada, 172).
Don't Stop Me Now ficou de fora: duas fontes deram 148 e 156.
