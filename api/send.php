<?php
header('Content-Type: application/json; charset=utf-8');
function out($code, $data) { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['ok' => false, 'error' => 'POST gerekli']);
$cfgFile = __DIR__ . '/config.php';
if (!is_file($cfgFile)) out(500, ['ok' => false, 'error' => 'config.php yok']);
$cfg = require $cfgFile;

$in = json_decode(file_get_contents('php://input'), true);
if (!is_array($in)) out(400, ['ok' => false, 'error' => 'Gecersiz istek']);
if (!hash_equals((string)$cfg['SEND_TOKEN'], (string)($in['token'] ?? ''))) out(401, ['ok' => false, 'error' => 'Gonderim anahtari hatali']);

$to = trim((string)($in['to'] ?? ''));
$replyTo = trim((string)($in['reply_to'] ?? ''));
$subject = trim(preg_replace('/[\r\n]+/', ' ', (string)($in['subject'] ?? '')));
$text = (string)($in['text'] ?? '');
$fromName = trim(preg_replace('/[\r\n<>"]+/', '', (string)($in['from_name'] ?? '')));
if (!filter_var($to, FILTER_VALIDATE_EMAIL)) out(400, ['ok' => false, 'error' => 'Alici adresi gecersiz']);
if ($replyTo !== '' && !filter_var($replyTo, FILTER_VALIDATE_EMAIL)) out(400, ['ok' => false, 'error' => 'Yanit adresi gecersiz']);
if ($subject === '' || mb_strlen($subject) > 200) out(400, ['ok' => false, 'error' => 'Konu bos ya da cok uzun']);
if ($text === '' || mb_strlen($text) > 20000) out(400, ['ok' => false, 'error' => 'Mesaj bos ya da cok uzun']);

$log = __DIR__ . '/sent.log';
$today = date('Y-m-d');
$count = 0;
if (is_file($log)) foreach (file($log) as $l) if (strpos($l, $today) === 0) $count++;
if ($count >= (int)$cfg['DAILY_LIMIT']) out(429, ['ok' => false, 'error' => 'Gunluk gonderim limiti doldu']);

$from = $cfg['MAIL_FROM'];
if ($fromName !== '' && preg_match('/<([^>]+)>/', $from, $m)) $from = $fromName . ' <' . $m[1] . '>';
$payload = ['from' => $from, 'to' => [$to], 'subject' => $subject, 'text' => $text];
if ($replyTo !== '') $payload['reply_to'] = $replyTo;

$ch = curl_init('https://api.resend.com/emails');
curl_setopt_array($ch, [
  CURLOPT_POST => true,
  CURLOPT_RETURNTRANSFER => true,
  CURLOPT_TIMEOUT => 20,
  CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $cfg['RESEND_API_KEY'], 'Content-Type: application/json'],
  CURLOPT_POSTFIELDS => json_encode($payload, JSON_UNESCAPED_UNICODE),
]);
$res = curl_exec($ch);
$code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$err = curl_error($ch);
curl_close($ch);
if ($res === false) out(502, ['ok' => false, 'error' => 'Resend baglantisi kurulamadi: ' . $err]);
$data = json_decode($res, true);
if ($code < 200 || $code >= 300) out(502, ['ok' => false, 'error' => $data['message'] ?? ('Resend hatasi ' . $code)]);

file_put_contents($log, $today . "\t" . date('H:i:s') . "\t" . $to . "\t" . ($data['id'] ?? '') . "\n", FILE_APPEND | LOCK_EX);
out(200, ['ok' => true, 'id' => $data['id'] ?? null]);
