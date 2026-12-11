import getpass, re, os
p=os.path.join(os.path.dirname(__file__),'..','api','config.php')
k=getpass.getpass("Resend anahtarini yapistir ve Enter'a bas (ekranda gorunmez): ").strip()
if not k.startswith('re_') or len(k)<20:
    print("Bu bir Resend anahtari gibi gorunmuyor (re_ ile baslamali). Dosya degismedi.")
else:
    s=open(p).read(); s=re.sub(r"'RESEND_API_KEY'\s*=>\s*'[^']*'", "'RESEND_API_KEY' => '"+k+"'", s); open(p,'w').write(s)
    print("Kaydedildi.")
