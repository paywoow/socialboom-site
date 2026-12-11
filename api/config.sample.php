<?php
// Bu dosyayi config.php olarak kopyalayip degerleri doldurun. config.php'yi kimseyle paylasmayin.
return [
  'RESEND_API_KEY' => 're_xxxxxxxxxxxxxxxx',            // resend.com > API Keys
  'MAIL_FROM'      => 'SocialBoom <davet@socialboom.co>', // Resend'de dogrulanmis alan adindan olmali
  'SEND_TOKEN'     => 'buraya-uzun-rastgele-bir-sifre',  // Admin panelde "Gonderim anahtari" alanina ayni deger girilir
  'DAILY_LIMIT'    => 100,                               // Resend ucretsiz plan gunluk limiti
];
