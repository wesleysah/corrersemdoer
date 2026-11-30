<?php
// Extra "Corra com alguém": quem comprou libera o app para UM e-mail de amigo.
require __DIR__ . '/_base.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function sai($o, $code = 200) { http_response_code($code); echo json_encode($o, JSON_UNESCAPED_UNICODE); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') sai(['ok' => false, 'erro' => 'Método inválido.'], 405);
$k = csd_cookie_chave();
if ($k === '') sai(['ok' => false, 'erro' => 'Entre no app com o e-mail da sua compra e tente de novo.'], 403);
$email = csd_norm($_POST['email'] ?? '');
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) sai(['ok' => false, 'erro' => 'Esse e-mail não parece certo. Confere e tenta de novo.']);
$fk = hash('sha256', $email);
if ($fk === $k) sai(['ok' => false, 'erro' => 'Esse é o seu e-mail. Digite o e-mail da pessoa que vai correr com você.']);

$trava = csd_trava();
$l = csd_lista();
$erro = '';
if (!csd_ativo($l, $k) || !csd_tem_extra($l, $k, 'amigo')) $erro = 'O acesso para um amigo ainda não aparece na sua compra. Comprou agora? Espere 1 minuto e tente de novo.';
elseif (!empty($l[$k]['amigo_k'])) $erro = 'Você já liberou o acesso para ' . ($l[$k]['amigo_m'] ?? 'um amigo') . '. Precisa trocar? Chama no Instagram @correrSemDoer.';
elseif (csd_ativo($l, $fk)) $erro = 'Essa pessoa já tem acesso ao app. Que tal dar para outra?';
if ($erro !== '') { csd_solta($trava); sai(['ok' => false, 'erro' => $erro]); }

$m = csd_mascara($email);
$l[$fk] = ['ativo' => true, 'em' => date('c'), 'pedido' => 'amigo', 'por' => $k];
if (!isset($l[$k])) $l[$k] = ['ativo' => false]; // testador sem registro
$l[$k]['amigo_k'] = $fk;
$l[$k]['amigo_m'] = $m;
csd_salva($l);
csd_solta($trava);
sai(['ok' => true, 'masc' => $m]);
