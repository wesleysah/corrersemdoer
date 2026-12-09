"""Gera /termos/, /privacidade/ e /reembolso/ do Correr Sem Doer."""
import os

EMPRESA = 'J D T DE SA LTDA'
CNPJ = '28.273.051/0001-06'
CIDADE = 'Mossoró/RN'
CONTATO = 'contato@corrersemdoer.com.br'
INSTA = '@correrSemDoer'
DATA = '28 de novembro de 2026'

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
body{max-width:720px;margin:0 auto;font-family:'Sora',Arial,sans-serif;color:#2547B5;background:#FBF8F0;-webkit-font-smoothing:antialiased;font-size:16px;line-height:1.6}
.topo{background:#E24A15;color:#FBF8F0;text-align:center;padding:30px 24px 32px}
.logo{display:inline-flex;flex-direction:column;align-items:center;font-weight:800;line-height:.84;font-size:20px;color:#FBF8F0;text-decoration:none}
.logo b{font-size:1.527em;letter-spacing:-0.065em}.logo span{color:#FFE14A;margin-top:-.06em;letter-spacing:-0.065em}
h1{margin-top:22px;font-size:30px;line-height:1.1;letter-spacing:-0.035em;font-weight:800}
.data{margin-top:8px;font-size:14px;font-weight:600}
main{padding:28px 24px 48px}
h2{margin-top:30px;font-size:20px;line-height:1.2;letter-spacing:-0.02em;font-weight:800}
p,li{margin-top:10px;max-width:65ch}
ul{padding-left:22px}
.destaque{margin-top:16px;padding:14px 16px;border-radius:14px;background:#FFF4B8;font-weight:600}
nav{margin-top:40px;padding-top:20px;border-top:2px solid #2547B5;display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px}
nav a,main a{color:#2547B5;font-weight:700}
'''

def pagina(slug, titulo, corpo):
    html = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} · Correr Sem Doer</title><meta name="theme-color" content="#E24A15">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="topo"><a class="logo" href="/" aria-label="Correr Sem Doer"><b>correr</b><span>sem doer</span></a>
<h1>{titulo}</h1><p class="data">Atualizado em {DATA}</p></header>
<main>{corpo}
<nav aria-label="Links legais"><a href="/">Página inicial</a><a href="/termos/">Termos de uso</a><a href="/privacidade/">Privacidade</a><a href="/reembolso/">Reembolso</a></nav>
</main></body></html>'''
    os.makedirs(f'/home/claude/corrersemdoer/{slug}', exist_ok=True)
    open(f'/home/claude/corrersemdoer/{slug}/index.html', 'w').write(html)

contato = f'<a href="mailto:{CONTATO}">{CONTATO}</a> ou pelo Instagram {INSTA}'

pagina('termos', 'Termos de uso', f'''
<p>Estes termos valem para quem compra e usa o Correr Sem Doer. Ao comprar ou usar o app, você concorda com eles.</p>
<h2>1. Quem somos</h2>
<p>O Correr Sem Doer é um produto da {EMPRESA}, CNPJ {CNPJ}, com sede em {CIDADE}. Fale com a gente pelo e-mail {contato}.</p>
<h2>2. O que é o produto</h2>
<p>Um aplicativo web de corrida para iniciantes, usado pelo navegador do celular, sem baixar nada em loja. Ele traz um plano de treinos até os 5 km, o semáforo da dor (um check-in depois de cada treino que ajusta o plano), fortalecimento, dicas de técnica e treino guiado por voz.</p>
<h2>3. Saúde em primeiro lugar</h2>
<p class="destaque">O app não substitui avaliação médica nem o acompanhamento de um profissional de educação física ou de um fisioterapeuta.</p>
<p>Antes de começar a correr, procure um médico, principalmente se você tem doença no coração, pressão alta, diabetes, dor no peito, tontura, lesão recente, está grávida ou não pratica atividade física há muito tempo. O app faz perguntas de segurança no começo e recomenda procurar um profissional quando a dor é forte, mas não faz diagnóstico.</p>
<p>Se sentir dor forte, falta de ar fora do normal, tontura ou dor no peito, pare na hora e procure atendimento. Você é responsável por respeitar os seus limites ao seguir os treinos.</p>
<p>O produto é voltado a maiores de 18 anos. Menores só devem usar com autorização e acompanhamento dos responsáveis.</p>
<h2>4. Compra e pagamento</h2>
<p>O pagamento é único, sem mensalidade, e é processado pela Cakto, plataforma de pagamentos responsável pelo checkout, pela cobrança e pelo e-mail de entrega. O preço e as formas de pagamento são os mostrados na página de vendas e no checkout no momento da compra.</p>
<h2>5. Acesso</h2>
<p>Depois da compra aprovada, o acesso é liberado para o e-mail usado na compra. Você entra no app digitando esse e-mail.</p>
<p>O acesso é pessoal e intransferível. Compartilhar o seu acesso com outras pessoas pode levar ao bloqueio.</p>
<p>O acesso ao app e aos planos extras comprados vale por 1 ano, contado da data da compra. É pagamento único, sem mensalidade: você paga uma vez e usa durante todo esse período. Compras feitas até 7 de dezembro de 2026 mantêm o acesso sem prazo de validade, como foi oferecido na época. Se um dia o app for encerrado, avisaremos os compradores por e-mail com pelo menos 90 dias de antecedência.</p>
<h2>6. Garantia</h2>
<p>Você tem 7 dias corridos, contados da compra, para pedir o reembolso integral, sem precisar explicar o motivo. Veja como pedir na <a href="/reembolso/">política de reembolso</a>.</p>
<h2>7. Funcionamento</h2>
<p>O app precisa de internet para abrir e é atualizado com frequência. Podemos melhorar, mudar ou tirar funções para manter o produto funcionando bem, sem reduzir o que foi oferecido na compra. Falhas técnicas podem acontecer; se algo não funcionar, fale com a gente.</p>
<h2>8. Direitos autorais</h2>
<p>Textos, treinos, áudios, ilustrações, personagens e a marca Correr Sem Doer pertencem à {EMPRESA}. Não é permitido copiar, revender ou distribuir o conteúdo, nem reproduzir, imitar, fazer engenharia reversa ou criar obras derivadas do app, de seu código, estrutura, metodologia ou design, por qualquer meio, inclusive com ferramentas de inteligência artificial. O acesso é pessoal e intransferível. Violações estão sujeitas às medidas previstas na Lei 9.610/98 (direitos autorais) e na Lei 9.609/98 (software).</p>
<h2>9. Mudanças nestes termos</h2>
<p>Podemos atualizar estes termos. A data no topo mostra a última versão. Mudanças importantes serão avisadas por e-mail.</p>
<h2>10. Foro</h2>
<p>Fica eleito o foro da comarca de {CIDADE}, sem prejuízo do direito do consumidor de propor ação no foro do seu domicílio, conforme o Código de Defesa do Consumidor.</p>
''')

pagina('privacidade', 'Política de privacidade', f'''
<p>Esta política explica quais dados o Correr Sem Doer usa, por quê e como você controla isso, de acordo com a Lei Geral de Proteção de Dados (LGPD, Lei 13.709/2018).</p>
<h2>1. Responsável pelos dados</h2>
<p>{EMPRESA}, CNPJ {CNPJ}, {CIDADE}. Contato para assuntos de privacidade: {contato}.</p>
<h2>2. Quais dados usamos</h2>
<ul>
<li><b>Na compra:</b> nome, e-mail, telefone, CPF e dados de pagamento são coletados pela Cakto, que processa o pagamento. Nós recebemos da Cakto o seu nome, o e-mail e os dados do pedido. Não temos acesso ao número do seu cartão.</li>
<li><b>No acesso ao app:</b> o e-mail da compra, que guardamos em forma de código (hash) para liberar a sua entrada, e um cookie que mantém você conectado no aparelho.</li>
<li><b>Dentro do app:</b> o seu nome, perfil, nível, dias de treino, respostas sobre dor e o histórico de treinos ficam salvos apenas no seu próprio celular. Eles não são enviados para os nossos servidores.</li>
<li><b>Na demonstração gratuita:</b> quem usa o app pelo link de convite tem o uso contado de forma anônima (um código aleatório do aparelho, quando o app é aberto e quando um treino é concluído), só para sabermos quantas pessoas usam a demonstração. Não coletamos nome, e-mail nem localização.</li>
<li><b>Na página de vendas:</b> dados de navegação, como páginas visitadas e cliques, podem ser registrados por ferramentas de medição de anúncios, como o Pixel da Meta, quando estiverem ativas.</li>
</ul>
<h2>3. Para que usamos</h2>
<ul>
<li>Entregar o produto e liberar o seu acesso (execução do contrato).</li>
<li>Dar suporte e avisar sobre mudanças importantes (execução do contrato e legítimo interesse).</li>
<li>Cumprir obrigações legais e fiscais (obrigação legal).</li>
<li>Medir e melhorar anúncios e a página de vendas (legítimo interesse ou consentimento, conforme o caso).</li>
</ul>
<h2>4. Dados de saúde</h2>
<p>As respostas sobre dor e o histórico de treinos ficam só no seu aparelho. Nós não recebemos nem guardamos essas informações. Se você limpar os dados do navegador ou apagar o app da tela, elas são apagadas.</p>
<h2>5. Com quem compartilhamos</h2>
<ul>
<li><b>Cakto:</b> pagamento, emissão do pedido e e-mail de entrega.</li>
<li><b>Hostinger:</b> hospedagem do site e do app.</li>
<li><b>Meta (Facebook e Instagram):</b> medição de anúncios, quando o Pixel estiver ativo.</li>
</ul>
<p>Não vendemos os seus dados.</p>
<h2>6. Por quanto tempo</h2>
<p>Mantemos o registro de acesso enquanto o produto existir ou enquanto você tiver acesso. Dados de pedidos são guardados pelo prazo exigido pela lei.</p>
<h2>7. Seus direitos</h2>
<p>Você pode pedir a confirmação de que usamos seus dados, o acesso a eles, a correção, a exclusão, a portabilidade e informações sobre com quem compartilhamos, além de revogar consentimentos. Basta escrever para {contato}. Respondemos em até 15 dias.</p>
<h2>8. Segurança</h2>
<p>O site usa conexão segura (https), o acesso é protegido por cookie assinado e os e-mails ficam guardados em forma de código, não em texto aberto.</p>
<h2>9. Mudanças nesta política</h2>
<p>Podemos atualizar esta política. A data no topo mostra a última versão.</p>
''')

pagina('reembolso', 'Política de reembolso', f'''
<p class="destaque">Você tem 7 dias de garantia. Se não gostar, devolvemos tudo.</p>
<h2>1. Prazo</h2>
<p>Você pode pedir o reembolso integral em até 7 dias corridos, contados a partir da data da compra, sem precisar explicar o motivo, conforme o artigo 49 do Código de Defesa do Consumidor.</p>
<h2>2. Como pedir</h2>
<ul>
<li>Pelo link de suporte que vem no e-mail de confirmação da compra, enviado pela Cakto; ou</li>
<li>Pela central de ajuda da Cakto: <a href="https://ajuda.cakto.com.br">ajuda.cakto.com.br</a>; ou</li>
<li>Escrevendo para {contato}, com o e-mail usado na compra.</li>
</ul>
<h2>3. Como o valor volta</h2>
<ul>
<li><b>Pix:</b> o valor volta para a conta de onde saiu o pagamento.</li>
<li><b>Cartão de crédito:</b> o estorno aparece na fatura em até 2 faturas, conforme o prazo da operadora do cartão.</li>
</ul>
<p>Os prazos de processamento seguem as regras da Cakto e das instituições de pagamento.</p>
<h2>4. Depois do reembolso</h2>
<p>Com o reembolso aprovado, o acesso ao app é encerrado automaticamente.</p>
<h2>5. Depois dos 7 dias</h2>
<p>Passado o prazo de garantia, não há reembolso, exceto se uma falha técnica nossa impedir o uso do app e não for resolvida depois que você nos avisar.</p>
''')
print('ok')
