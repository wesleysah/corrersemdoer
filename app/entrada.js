/* Entrada do app: leva quem abriu dentro de outro app (WhatsApp, Instagram) ao navegador do celular e, de lá, ao ícone na tela.
   Quem usa: app/index.php (tela de entrada) e app/index.html (o app).
   Nada aqui tranca quem já tem treino guardado neste aparelho nem quem comprou antes da mudança (CSD_ICONE_DESDE, em api/_base.php).
   Mudou este arquivo? Aumente o ?v= dele nos dois: a hospedagem guarda por dias. */
const CsdEntrada = (() => {
  const ua = navigator.userAgent || '', q = new URLSearchParams(location.search);
  const android = /Android/i.test(ua), iphone = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const celular = android || iphone;
  const sessao = (k, v) => { try { return v === undefined ? sessionStorage.getItem(k) : sessionStorage.setItem(k, v); } catch (e) { return null; } };
  const modoApp = () => { try { return navigator.standalone === true || ['standalone', 'fullscreen', 'minimal-ui'].some(m => matchMedia('(display-mode: ' + m + ')').matches); } catch (e) { return false; } };
  /* Em alguns Android o ícone é só um atalho e abre no navegador. O endereço do ícone leva ?icone=1, e ali os dados
     são os mesmos do navegador: conta como ícone, para ninguém ficar do lado de fora. */
  if (android && q.has('icone')) sessao('csd-icone', '1');
  const noIcone = () => modoApp() || (android && sessao('csd-icone') === '1');
  /* WhatsApp se apresenta como WAiOS (iPhone) e WA4A (Android). No Android, "; wv)" é qualquer app com navegador próprio.
     No iPhone, navegador próprio de app não traz "Safari/". O que não der para reconhecer cai nos passos do ícone, que funcionam ali também. */
  const zap = /WAiOS|WA4A|WhatsApp\//i.test(ua);
  const dentro = celular && !modoApp() && (zap || /Instagram|FBAN|FBAV|FB_IAB|Messenger|TikTok|musical_ly|BytedanceWebview|GSA\//i.test(ua) || (android ? /; ?wv\)/.test(ua) : !/Safari\//.test(ua)));
  /* treino guardado neste aparelho: nunca pôr tela nenhuma na frente */
  const temDados = () => { try { return (JSON.parse(localStorage.getItem('csd_app_v1') || '{}') || {}).ok === true; } catch (e) { return false; } };

  /* endereço que o botão abre fora do app onde a pessoa está. Leva a marca nav=1: quem volta com ela já tentou uma vez */
  const comMarca = u => { const x = new URL(u); x.searchParams.delete('entrada'); x.searchParams.set('nav', '1'); return x.href; };
  function externo(url, qualquer) {
    const u = comMarca(url);
    if (iphone) return 'x-safari-' + u;
    return 'intent://' + u.replace(/^https?:\/\//, '') + '#Intent;scheme=https;action=android.intent.action.VIEW;category=android.intent.category.BROWSABLE;' + (qualquer ? '' : 'package=com.android.chrome;') + 'S.browser_fallback_url=' + encodeURIComponent(u) + ';end';
  }
  async function copia(t) {
    try { await navigator.clipboard.writeText(t); return true; } catch (e) { /* navegador de dentro de app pode recusar */ }
    const a = document.createElement('textarea'); a.value = t; a.setAttribute('readonly', ''); a.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    document.body.append(a); a.select(); a.setSelectionRange(0, t.length);
    let ok = false; try { ok = document.execCommand('copy'); } catch (e) { } a.remove(); return ok;
  }

  let pede = null, quando = () => { };
  /* só na tela de entrada: dentro do app o navegador segue oferecendo a instalação como sempre */
  function ouve(f) { quando = f; }
  addEventListener('beforeinstallprompt', e => { if (!document.documentElement.classList.contains('fora')) return; e.preventDefault(); pede = e; quando('pode'); });
  addEventListener('appinstalled', () => { pede = null; quando('pronto'); });
  return { android, iphone, celular, dentro, zap, noIcone, temDados, externo, copia, q, ouve,
    marcado: q.has('nav'), podeInstalar: () => !!pede,
    instala: async () => { const p = pede; if (!p) return ''; pede = null; p.prompt(); try { return (await p.userChoice).outcome; } catch (e) { return ''; } } };
})();

/* ---------- as telas (app/index.php) ---------- */
CsdEntrada.telas = (() => {
  const E = CsdEntrada, AZ = '#0A7AFF';
  const sv = d => '<svg viewBox="0 0 24 24" fill="none" stroke="' + AZ + '" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>';
  const IC = {
    comp: sv('<path d="M12 3v12M7.8 7L12 2.8 16.2 7M8 10.5H6A1.5 1.5 0 0 0 4.5 12v7.5A1.5 1.5 0 0 0 6 21h12a1.5 1.5 0 0 0 1.5-1.5V12a1.5 1.5 0 0 0-1.5-1.5h-2"/>'),
    mais: sv('<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M12 8v8M8 12h8"/>'),
    pontos: sv('<g fill="' + AZ + '" stroke="none"><circle cx="12" cy="4.5" r="2.2"/><circle cx="12" cy="12" r="2.2"/><circle cx="12" cy="19.5" r="2.2"/></g>'),
    cel: sv('<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M12 8.5v7M8.5 12h7"/>'),
    app: '<img src="/app/icones/icone-180.png" alt="">' };
  const PASSOS = {
    iphone: [['comp', 'Toque em <em>Compartilhar</em>', 'Não achou? Toque antes nos três&nbsp;pontinhos.'],
      ['mais', 'Toque em <em>Adicionar à&nbsp;Tela&nbsp;de&nbsp;Início</em>', 'Não apareceu? Role a lista ou toque em “Ver&nbsp;Mais”.'],
      ['<i>Adicionar</i>', 'Confirme', 'Deixe ligado “Abrir como App da&nbsp;Web”, se&nbsp;aparecer.']],
    android: [['pontos', 'Toque nos <em>três&nbsp;pontinhos</em>', 'Ficam no canto de cima, à&nbsp;direita.'],
      ['cel', 'Toque em <em>Adicionar à&nbsp;tela&nbsp;inicial</em>', 'Em alguns celulares, é “Instalar&nbsp;app”.'],
      ['<i>Instalar</i>', 'Confirme', 'Se pedir pra escolher, não use “Criar&nbsp;atalho”.']] };
  const passos = lista => '<ol class="ps">' + lista.map((p, i) => '<li class="pp' + (p[3] ? ' ok' : '') + '">' + (lista.length > 1 ? '<span class="n">' + (i + 1) + '</span>' : '') + '<span class="tx"><b>' + p[1] + '</b><small>' + p[2] + '</small></span>' + (p[0] ? '<span class="ic">' + (IC[p[0]] || p[0]) + '</span>' : '') + '</li>').join('') + '</ol>';
  const lk = (a, t) => '<button type="button" class="lk" data-en="' + a + '">' + t + '</button>';
  const href = (u, qualquer) => E.externo(u, qualquer).replace(/&/g, '&amp;');
  const copiar = cls => '<button type="button" class="bt ' + (cls || '') + '" data-en="copiar">Copiar o link</button>';

  /* jaUsava === false: comprou há pouco e já digitou o e-mail. Sem este aviso, voltar aos passos parece que o acesso falhou. */
  const certo = o => o.jaUsava === false ? '<p class="nota" style="margin-top:0"><b>Seu e-mail está&nbsp;certo.</b> Falta só colocar o app na tela e abrir pelo&nbsp;ícone.</p>' : '';

  /* o = {el, topo (html da logo), joelho (html do desenho), url, jaUsava (mostrar a saída de quem já usava), qr, aoForm} */
  function monta(o) {
    let tela = o.tela || (!E.celular ? 'pc' : E.dentro ? 'dentro' : 'passos');
    const saida = o.jaUsava ? lk('form', 'Eu já usava o app antes') : '';
    const cab = (h, p, j) => '<header class="topo' + (j ? ' comj' : '') + '">' + o.topo + '<h1>' + h + '</h1><p>' + p + '</p>' + (j ? o.joelho : '') + '</header>';
    const T = {
      dentro: () => cab('Abra no navegador<br>do celular', 'Você está dentro ' + (E.zap ? 'do&nbsp;WhatsApp' : 'de&nbsp;outro&nbsp;app') + '.<br>Aqui, o seu treino pode se&nbsp;perder.', 1) +
        '<div class="wrap">' + certo(o) + '<a class="bt" data-en="abrir" href="' + href(o.url, E.marcado) + '">Abrir agora</a>' +
        '<p class="nota"><b>Não abriu?</b> Toque nos três pontinhos, no canto da tela, e escolha abrir no navegador. Ou&nbsp;copie o&nbsp;link.</p>' + copiar('leve') +
        lk('passos', 'Já estou no navegador') + saida + '</div>',
      passos: () => cab('Coloque o app<br>na tela do celular', 'Ele abre pelo ícone, e o seu treino<br>fica guardado lá.') +
        '<div class="wrap">' + certo(o) + (E.podeInstalar() ? '<button type="button" class="bt" data-en="instalar">Colocar na tela agora</button><p class="ou">Se o botão não funcionar,<br>faça assim:</p>' : '') +
        passos(PASSOS[E.iphone ? 'iphone' : 'android'].concat([['app', 'Abra pelo ícone&nbsp;laranja', 'É lá que você entra com o&nbsp;e-mail da&nbsp;compra.', 1]])) +
        lk('ajuda', 'Não consegui colocar') + saida + '</div>',
      ajuda: () => cab('Vamos resolver<br>isso juntos', 'Veja qual destes é o seu caso.') + '<div class="wrap">' +
        passos((E.iphone ? [
          ['Não aparece “Adicionar à Tela de&nbsp;Início”', 'Role a lista até o fim ou toque em “Ver&nbsp;Mais”.'],
          ['O ícone abre o navegador', 'Apague o ícone e refaça. No fim, deixe ligado “Abrir como App da&nbsp;Web”.'],
          ['Não acho o ícone', 'Ele fica na última tela do celular. Ou arraste para baixo e busque “Correr&nbsp;Sem&nbsp;Doer”.'],
          ['Está dentro de outro app', 'Copie o link, abra o navegador do celular e cole&nbsp;lá.']]
          : [
          ['Não aparece “Adicionar à tela&nbsp;inicial”', 'Procure por “Instalar app” ou “Adicionar&nbsp;página&nbsp;a”.'],
          ['O ícone abre o navegador', 'Apague o ícone e refaça. Escolha “Instalar”, não “Criar&nbsp;atalho”.'],
          ['Não acho o ícone', 'Abra a lista de aplicativos e busque “Correr&nbsp;Sem&nbsp;Doer”.'],
          ['Seu navegador não tem essa opção', 'Toque no botão abaixo pra abrir em&nbsp;outro.']]).map(x => ['', x[0], x[1]])) +
        (E.iphone ? copiar('esp') : '<a class="bt esp" data-en="abrir" href="' + href(o.url) + '">Abrir em outro navegador</a>' + copiar('leve')) +
        '<p class="nota"><b>Ainda não deu?</b> Chama a&nbsp;gente no&nbsp;Instagram: @correrSemDoer</p>' + lk('passos', 'Voltar aos passos') + '</div>',
      pronto: () => cab('Pronto! Agora<br>abra pelo ícone', 'Ele aparece na tela do celular<br>em alguns segundos.', 1) +
        '<div class="wrap">' + passos([['app', 'Toque no ícone&nbsp;laranja', 'Entre com o e-mail da compra e&nbsp;comece o seu&nbsp;plano.', 1]]) + lk('sumiu', 'Não achei o ícone') + '</div>',
      sumiu: () => cab('Vamos achar<br>o seu ícone', 'Às vezes ele vai direto para<br>a lista de aplicativos.') + '<div class="wrap">' +
        passos([['', 'Abra a lista de&nbsp;aplicativos', 'Na tela inicial, arraste de baixo para&nbsp;cima.'], ['', 'Procure por <em>Correr&nbsp;Sem&nbsp;Doer</em>', 'Use a busca, no alto da&nbsp;lista.'], ['app', 'Toque no ícone&nbsp;laranja', 'Entre com o e-mail da&nbsp;compra.', 1]]) +
        '<p class="nota"><b>Não está na&nbsp;lista?</b> Espere 1&nbsp;minuto e olhe de novo. Se não aparecer, refaça os&nbsp;passos.</p>' + lk('passos', 'Refazer os passos') + '</div>',
      pc: () => cab('Abra no<br>seu celular', o.qr ? 'Aponte a câmera do celular<br>para o código.' : 'Abra este mesmo link nele.') +
        '<div class="wrap">' + (o.qr ? '<img class="qr" src="' + o.qr + '" alt="Código para abrir o app no celular">' : '') + copiar('leve') + saida + '</div>' };
    const desenha = () => { o.el.innerHTML = T[tela]().replace(/e-mail/g, '<span class="nq">e-mail</span>'); };
    const vai = t => { tela = t; desenha(); scrollTo(0, 0); };
    E.ouve(que => { if (que === 'pronto') vai('pronto'); else if (tela === 'passos') desenha(); });
    o.el.addEventListener('click', async e => {
      const b = e.target.closest('[data-en]'); if (!b) return; const a = b.dataset.en;
      if (a === 'abrir') return; // é um link de verdade: o toque da pessoa é que abre
      e.preventDefault();
      if (a === 'copiar') { const t = 'Copiar o link'; b.textContent = await E.copia(o.url) ? 'Link copiado' : 'Não consegui copiar'; setTimeout(() => { b.textContent = t; }, 2200); }
      else if (a === 'instalar') { b.disabled = true; if (await E.instala() === 'accepted') vai('pronto'); else desenha(); }
      else if (a === 'form') o.aoForm();
      else vai(a);
    });
    desenha();
  }
  return { monta };
})();
