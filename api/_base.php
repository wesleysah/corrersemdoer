<?php
// Base do acesso: dados ficam fora da pasta pública.
define('CSD_DADOS', dirname(__DIR__, 2) . '/csd-dados');
define('CSD_PRODUTO', '3bb3e75a-755e-4db8-80bb-3b6059a90e47');
define('CSD_WEBHOOK_HASH', '9772e202b36ce444e343f09c51022faede2f3ced7ce8738b0ee65826dce2789e');
// Link de convite (app sem bloqueio para testes). Para cancelar todos os convites, troque este hash.
define('CSD_CONVITE_HASH', '011f92d043a19d8ecd5e6536f3f28d7d69cc8a399d70c82fada8a347aa92ec81');
function csd_convite_ok($c) { $c = (string)$c; return $c !== '' && strlen($c) < 80 && hash_equals(CSD_CONVITE_HASH, hash('sha256', $c)); }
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
function csd_salva($l) {
  $f = CSD_DADOS . '/compradores.json';
  file_put_contents($f, json_encode($l, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT), LOCK_EX);
  @chmod($f, 0600);
}
// Testadores liberados à mão (só o hash do e-mail, nunca o e-mail). Para tirar alguém, apague a linha.
const CSD_TESTADORES = [
  'b8bcf31ef42a40393c9ccc5c0684c47e60b6e3a0e810fc39f8a45f158b55aa15', // amigo 1 (29/11/2026)
  '919e4aae54ff9d9108a44c1be39a82310bb3eb16fe9678625c638d9c9a767602', // amigo 2 (29/11/2026)
];
function csd_ativo($l, $k) { return in_array($k, CSD_TESTADORES, true) || (isset($l[$k]) && !empty($l[$k]['ativo'])); }
function csd_tem($email) {
  $l = csd_lista(); $k = hash('sha256', csd_norm($email));
  return csd_ativo($l, $k);
}
function csd_cookie_valor($email) {
  $exp = time() + 365 * 86400; $k = hash('sha256', csd_norm($email));
  return $k . '.' . $exp . '.' . hash_hmac('sha256', $k . '.' . $exp, csd_segredo());
}
function csd_cookie_ok() {
  $c = $_COOKIE['csd'] ?? '';
  $p = explode('.', $c);
  if (count($p) !== 3) return false;
  [$k, $exp, $sig] = $p;
  if ((int)$exp < time()) return false;
  if (!hash_equals(hash_hmac('sha256', $k . '.' . $exp, csd_segredo()), $sig)) return false;
  return csd_ativo(csd_lista(), $k);
}
