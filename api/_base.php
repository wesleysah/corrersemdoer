<?php
// Base do acesso: dados ficam fora da pasta pública.
define('CSD_DADOS', dirname(__DIR__, 2) . '/csd-dados');
define('CSD_PRODUTO', '3bb3e75a-755e-4db8-80bb-3b6059a90e47');
define('CSD_WEBHOOK_HASH', '9772e202b36ce444e343f09c51022faede2f3ced7ce8738b0ee65826dce2789e');
// Link de convite (app sem bloqueio para testes). Para cancelar todos os convites, troque este hash.
define('CSD_CONVITE_HASH', '011f92d043a19d8ecd5e6536f3f28d7d69cc8a399d70c82fada8a347aa92ec81');
// Demonstração pelo link de convite. Data de fim no formato 'AAAA-MM-DD' (vazio = sem fim).
define('CSD_DEMO_FIM', '2027-01-01'); // acesso pelo convite vale até 31/12/2026 inclusive
define('CSD_DEMO_LINK', 'https://pay.cakto.com.br/yxjvbna?utm_source=demo&utm_medium=app&utm_campaign=fim_demo');
// Chave do painel de uso da demonstração (/api/uso.php?k=...). Só o hash fica no código.
define('CSD_PAINEL_HASH', 'baf842ce62e5c91b1f90deaf3c417b22bb0a28c16e16fb3ab0aa4278b4aff672');
define('CSD_PAINEL_HASH2', '95a4554826c4250f8cc00d1c03fa1fafe8fbefd883110b403416fc9fea023b1b'); // segunda chave do painel (10/12/2026)
function csd_demo_acabou() { return CSD_DEMO_FIM !== '' && time() >= strtotime(CSD_DEMO_FIM . ' 00:00:00 America/Fortaleza'); }
// Robôs e agentes de IA que leem páginas (ChatGPT, Claude, Manus, Perplexity etc.).
function csd_robo_ia() {
  $ua = (string)($_SERVER['HTTP_USER_AGENT'] ?? '');
  if ($ua === '') return true;
  return (bool)preg_match('/GPTBot|ChatGPT|OAI-SearchBot|OpenAI|Claude|anthropic|Perplexity|Manus|Google-Extended|GoogleOther|Gemini|CCBot|Bytespider|meta-externalagent|FacebookBot|Applebot-Extended|cohere|Diffbot|YouBot|DuckAssistBot|MistralAI|PetalBot|Amazonbot|python-requests|python-httpx|aiohttp|axios|node-fetch|undici|Go-http-client|curl|Wget|HeadlessChrome|Playwright|Puppeteer|Scrapy/i', $ua);
}
function csd_convite_ok($c) { $c = (string)$c; return $c !== '' && strlen($c) < 80 && hash_equals(CSD_CONVITE_HASH, hash('sha256', $c)); }
// App só pelo ícone na tela do celular: vale para quem comprou deste momento em diante (horário de Fortaleza), ex.: '2027-01-02 10:00:00'.
// Quem comprou antes continua entrando como sempre, no navegador ou no ícone. '' = ainda não vale para ninguém.
const CSD_ICONE_DESDE = '2026-12-31 19:40:00';
if (!is_dir(CSD_DADOS)) { @mkdir(CSD_DADOS, 0700, true); }
function csd_segredo() {
  $f = CSD_DADOS . '/segredo.txt';
  if (!is_file($f)) { file_put_contents($f, bin2hex(random_bytes(32)), LOCK_EX); @chmod($f, 0600); }
  return trim(file_get_contents($f));
}
function csd_norm($e) { $e = preg_replace('/[\s\x{00A0}\x{200B}-\x{200D}\x{2060}\x{FEFF}]+/u', '', (string)$e); return mb_strtolower($e ?? '', 'UTF-8'); }
function csd_log($o) { @file_put_contents(CSD_DADOS . '/tentativas.log', json_encode($o, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX); }
function csd_lista() {
  $f = CSD_DADOS . '/compradores.json';
  if (!is_file($f)) return [];
  $d = json_decode(file_get_contents($f), true);
  return is_array($d) ? $d : [];
}
// Trava a lista enquanto um pedido lê e grava (evita um webhook apagar o que o outro gravou).
function csd_trava() { $f = fopen(CSD_DADOS . '/lista.lock', 'c'); if ($f) flock($f, LOCK_EX); return $f; }
function csd_solta($f) { if ($f) { flock($f, LOCK_UN); fclose($f); } }
function csd_salva($l) {
  $f = CSD_DADOS . '/compradores.json';
  file_put_contents($f, json_encode($l, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT), LOCK_EX);
  @chmod($f, 0600);
}
// Testadores liberados à mão (só o hash do e-mail, nunca o e-mail). Para tirar alguém, apague a linha.
const CSD_TESTADORES = [
  'b8bcf31ef42a40393c9ccc5c0684c47e60b6e3a0e810fc39f8a45f158b55aa15', // amigo 1 (29/11/2026)
  '919e4aae54ff9d9108a44c1be39a82310bb3eb16fe9678625c638d9c9a767602', // amigo 2 (29/11/2026)
  'a4d07cd4247485bc60f487c1361022fe18385d140cc30699d842930a2c2b7d2b', // Wesley, dono do app: acesso e todos os extras (13/12/2026)
];
// Extras vendidos como order bump (ou avulsos, pela aba Extras do app). Cada um é um produto na Cakto.
// Preencha com o ID do produto na Cakto. Vazio = extra ainda não está à venda.
const CSD_EXTRAS_PROD = [
  '10k'   => 'd4450aaf-63b6-4bb5-a111-aae2ef7a751b', // Do 5K aos 10K
  'amigo' => 'cc0bbfa1-3056-4067-b3d6-45139a864a5d', // Acesso para um amigo
  'tenis'    => '1f29b33d-e6a2-4245-bb2a-e0446000990c', // Guia do primeiro tênis (R$ 9,90)
  'comida'   => '534a98bb-ad15-4bcb-8465-408f938461b5', // Alimentação do corredor iniciante (R$ 14,90)
  'playlist' => '2dd4f022-1f76-464a-8b99-8fabc72139bc', // Playlist de cadência (R$ 7,90)
];
function csd_extra_do_produto($prod) { foreach (CSD_EXTRAS_PROD as $x => $id) { if ($id !== '' && $id === $prod) return $x; } return ''; }
function csd_ativo($l, $k) {
  if (in_array($k, CSD_TESTADORES, true)) return true;
  if (!isset($l[$k]) || empty($l[$k]['ativo'])) return false;
  // Acesso dado por um amigo: vale enquanto quem deu continua com o app e com o extra.
  $por = $l[$k]['por'] ?? '';
  if ($por !== '') return csd_tem_extra($l, $por, 'amigo') && csd_ativo($l, $por);
  return true;
}
// Quem pode usar o app também fora do ícone: comprou antes da mudança (ou não tem data guardada), é testador, ganhou o acesso
// de quem comprou antes, ou foi liberado à mão ("navegador": true no registro, para quem não consegue mesmo pôr o ícone).
function csd_livre_do_icone($l, $k) {
  $desde = CSD_ICONE_DESDE === '' ? 0 : (int)strtotime(CSD_ICONE_DESDE . ' America/Fortaleza');
  if (!$desde || in_array($k, CSD_TESTADORES, true) || !empty($l[$k]['navegador'])) return true;
  $por = (string)($l[$k]['por'] ?? '');
  foreach ($por === '' ? [$k] : [$k, $por] as $x) {
    if ($x === $por && in_array($x, CSD_TESTADORES, true)) return true;
    $em = strtotime((string)($l[$x]['em'] ?? ''));
    if (!$em || $em < $desde) return true;
  }
  return false;
}
function csd_tem_extra($l, $k, $x) {
  if (in_array($k, CSD_TESTADORES, true)) return true;
  return !empty($l[$k]['extras'][$x]);
}
function csd_tem($email) {
  $l = csd_lista(); $k = hash('sha256', csd_norm($email));
  return csd_ativo($l, $k);
}
function csd_cookie_valor($email) {
  $exp = time() + 365 * 86400; $k = hash('sha256', csd_norm($email));
  return $k . '.' . $exp . '.' . hash_hmac('sha256', $k . '.' . $exp, csd_segredo());
}
// Chave (hash do e-mail) de quem entrou com e-mail, ou '' se o cookie não vale.
function csd_cookie_chave() {
  $c = $_COOKIE['csd'] ?? '';
  $p = explode('.', $c);
  if (count($p) !== 3) return '';
  [$k, $exp, $sig] = $p;
  if ((int)$exp < time()) return '';
  if (!hash_equals(hash_hmac('sha256', $k . '.' . $exp, csd_segredo()), $sig)) return '';
  return $k;
}
function csd_cookie_ok() {
  $k = csd_cookie_chave();
  return $k !== '' && csd_ativo(csd_lista(), $k);
}
// O que o app recebe sobre os extras de quem está usando ($k vazio = entrou pelo link de teste: tudo liberado para ver).
function csd_extras_app($k) {
  if ($k === '') return ['10k' => true, 'amigo' => true, 'tenis' => true, 'comida' => true, 'playlist' => true, 'amigoEmail' => '', 'podeConvidar' => false];
  $l = csd_lista();
  return [
    '10k' => csd_tem_extra($l, $k, '10k'),
    'amigo' => csd_tem_extra($l, $k, 'amigo'),
    'tenis' => csd_tem_extra($l, $k, 'tenis'),
    'comida' => csd_tem_extra($l, $k, 'comida'),
    'playlist' => csd_tem_extra($l, $k, 'playlist'),
    'amigoEmail' => (string)($l[$k]['amigo_m'] ?? ''),
    'podeConvidar' => true,
    // Código de indicação de quem compartilha (vai no link do convite como utm_content).
    'ref' => strtoupper(substr(hash('sha256', 'csd-ref|' . $k), 0, 6)),
  ];
}
function csd_mascara($email) {
  [$u, $d] = array_pad(explode('@', $email, 2), 2, '');
  return mb_substr($u, 0, 2, 'UTF-8') . str_repeat('•', max(3, min(6, mb_strlen($u, 'UTF-8') - 2))) . '@' . $d;
}
// Entrega o app com os extras de quem está usando.
// $novo: comprou depois de CSD_ICONE_DESDE. O app aberto fora do ícone, sem treino guardado no aparelho, volta para a tela de entrada.
function csd_entrega_app($k, $html = null, $novo = false) {
  $h = $html ?? file_get_contents(dirname(__DIR__) . '/app/index.html');
  if ($novo) $h = preg_replace('/<html /', '<html data-so-icone ', $h, 1);
  $js = '<script>window.CSD_EXTRAS=' . json_encode(csd_extras_app($k), JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP) . ';</script>';
  $i = strpos($h, '</head>');
  echo $i === false ? $js . $h : substr_replace($h, $js, $i, 0);
}
