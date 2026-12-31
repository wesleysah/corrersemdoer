#!/usr/bin/env python3
"""Monta a versão de teste da entrada, para https://corrersemdoer.com.br/app-teste/ :  python3 producao/entrada/pacote-teste.py PASTA_DE_SAIDA

Fica no mesmo site do app, então tudo que o navegador guarda troca de nome (localStorage, sessionStorage, cookie) e o servidor usa
outra pasta de dados (csd-dados-teste). Nada aqui lê nem grava compra, acesso ou treino do app no ar.
Desenhos, vozes e vídeos vêm do app no ar, só para leitura. Compradores de mentira: novo@teste.com, antigo@teste.com e amigo@teste.com.
Cada envio para a main troca o site inteiro e tira esta pasta do ar: se isso acontecer durante o teste, envie de novo."""
import re, shutil, sys
from pathlib import Path
import segno  # pip install segno
AQUI, SAI, B = Path(__file__).resolve().parents[2], Path(sys.argv[1]), '/app-teste/'
if SAI.exists(): sys.exit('A pasta de saída já existe: escolha outra.')
(SAI / 'api').mkdir(parents=True); (SAI / 'comecar').mkdir()
for f in ['index.html', 'index.php', 'entrada.js', 'manifest.webmanifest', 'joelho-oi.svg', '.htaccess']: shutil.copy(AQUI / 'app' / f, SAI / f)
for f in ['_base.php', 'amigo.php']: shutil.copy(AQUI / 'api' / f, SAI / 'api' / f)
def muda(f, *pares):
    p = SAI / f; s = p.read_text()
    for a, b in pares:
        if a not in s: sys.exit(f'{f}: não achei {a[:70]!r}')
        s = s.replace(a, b)
    p.write_text(s)
def rotas(f):  # /app/ vira /app-teste/, menos os ícones, as vozes e os áudios, que vêm do app no ar
    p = SAI / f; p.write_text(re.sub(r'/app/(?!icones/|audio/|lib/|sp-audio)', B, p.read_text()))
for f in ['index.html', 'index.php', 'entrada.js', 'manifest.webmanifest', 'api/_base.php']: rotas(f)
NOMES = [("'csd_app_v1'", "'teste_csd_app_v1'")]
muda('index.html', *NOMES, ("'csd_", "'teste_csd_"), ("'/api/", f"'{B}api/"), ("fetch('audio/'", "fetch('/app/audio/'"), ('src="icones/', 'src="/app/icones/'),
     ('https://corrersemdoer.com.br/app e digita', 'https://corrersemdoer.com.br/app-teste/ e digita'), ('<title>Correr Sem Doer</title>', '<title>Correr Sem Doer (teste)</title>'),
     ('app-title" content="Correr Sem Doer"', 'app-title" content="Teste CSD"'))
muda('entrada.js', *NOMES, ("'csd-icone'", "'teste-csd-icone'"))
muda('index.php', ("dirname(__DIR__) . '/api/_base.php'", "__DIR__ . '/api/_base.php'"), ("setcookie('csd',", "setcookie('csd_teste',"), ("setcookie('csdc'", "setcookie('csdc_teste'"), ("$_COOKIE['csdc']", "$_COOKIE['csdc_teste']"),
     ("'path' => '/',", f"'path' => '{B}',"), ('app-title" content="Correr Sem Doer"', 'app-title" content="Teste CSD"'),
     ('<p class="mais">', '<p class="mais" style="padding-bottom:16px"><b>Só no teste:</b> use novo@teste.com, antigo@teste.com ou amigo@teste.com</p>\n<p class="mais">'),
     ('</body></html>', """<script>
{const E=CsdEntrada,d=document.createElement('p');d.style.cssText='padding:0 24px 32px;font:400 12px/1.45 Arial,sans-serif;text-align:center;color:#34479A;overflow-wrap:anywhere';document.body.append(d);
d.textContent='Só no teste: '+[E.iphone?'iPhone':E.android?'Android':'computador',E.zap?'dentro do WhatsApp':E.dentro?'dentro de outro app':'navegador comum',E.noIcone()?'pelo ícone':'fora do ícone',E.marcado?'veio do botão':'',navigator.userAgent.replace(/^Mozilla\\/5\\.0 /,'')].filter(Boolean).join(' · ')}</script>
</body></html>"""))
muda('manifest.webmanifest', ('"name": "Correr Sem Doer",\n "short_name": "Correr Sem Doer"', '"name": "Correr Sem Doer (teste)",\n "short_name": "Teste CSD"'))
muda('api/_base.php', ("define('CSD_DADOS', dirname(__DIR__, 2) . '/csd-dados');", "define('CSD_DADOS', getenv('CSD_DADOS_TESTE') ?: dirname(__DIR__, 3) . '/csd-dados-teste');"),
     ("dirname(__DIR__) . '" + B + "index.html'", "dirname(__DIR__) . '/index.html'"),
     ("$_COOKIE['csd']", "$_COOKIE['csd_teste']"),
     ("  if (!is_file($f)) return [];\n", """  if (!is_file($f)) { // compras de mentira, só deste teste
    $c = fn($e) => hash('sha256', $e);
    return [
      $c('novo@teste.com') => ['ativo' => true, 'em' => '2027-06-01T10:00:00-03:00', 'pedido' => 'teste'],
      $c('antigo@teste.com') => ['ativo' => true, 'em' => '2026-12-20T10:00:00-03:00', 'pedido' => 'teste', 'extras' => ['10k' => true, 'amigo' => true, 'tenis' => true], 'amigo_k' => $c('amigo@teste.com'), 'amigo_m' => 'am•••@teste.com'],
      $c('amigo@teste.com') => ['ativo' => true, 'em' => '2027-06-01T10:00:00-03:00', 'pedido' => 'amigo', 'por' => $c('antigo@teste.com')],
    ];
  }
"""))
p = SAI / 'api/_base.php'; s = p.read_text()
s = re.sub(r"const CSD_ICONE_DESDE = '[^']*';", "const CSD_ICONE_DESDE = '2026-12-31 00:00:00';", s)
s = re.sub(r"const CSD_TESTADORES = \[.*?\];", "const CSD_TESTADORES = [];", s, flags=re.S)                        # ninguém de verdade no teste
for n in ['CSD_WEBHOOK_HASH', 'CSD_CONVITE_HASH', 'CSD_PAINEL_HASH', 'CSD_PAINEL_HASH2']: s = re.sub(rf"define\('{n}', '[0-9a-f]+'\)", f"define('{n}', 'desligado-no-teste')", s)
p.write_text(s)
(SAI / 'comecar/index.html').write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Correr Sem Doer (teste)</title><body style="background:#E24A15"><a href="' + B + '" style="color:#fff">Abrir o app</a><script>location.replace("' + B + '")</script>')
h = SAI / '.htaccess'; h.write_text(h.read_text().replace('DirectoryIndex index.php', 'DirectoryIndex index.php index.html').rstrip() + '\nRewriteRule ^api/_ - [F,L]\n<IfModule mod_headers.c>\nHeader set X-Robots-Tag "noindex, nofollow"\n<FilesMatch "\\.(html|js|svg|webmanifest)$">\nHeader set Cache-Control "no-cache, must-revalidate"\n</FilesMatch>\n</IfModule>\n')
segno.make('https://corrersemdoer.com.br' + B, error='m').save(str(SAI / 'qr-entrada.svg'), border=0, dark='#2547B5', light=None, scale=4)
sobra = [f'{p.name}: {m}' for p in SAI.rglob('*') if p.suffix in ('.html', '.js', '.php') for m in re.findall(r"['\"]csd_(?:app|swipe|copia|uso)\w*|_COOKIE\['csdc?'\]|setcookie\('csdc?'|/csd-dados'|(?<!__DIR__ \. )['\"]/api/|['\"=]/app/(?!icones|audio|lib|sp-audio)[^'\"]*", p.read_text())]
if sobra: sys.exit('Ainda usa coisa do app no ar: ' + '; '.join(sobra))
print('Pronto:', SAI, sum(p.is_file() for p in SAI.rglob('*')), 'arquivos')
