import json, re, ssl, sys, urllib.request, urllib.parse, concurrent.futures as cf, threading
apps=json.load(open("apps_raw.json"))
def dom(u):
    try: h=urllib.parse.urlparse(u if "://" in u else "http://"+u).hostname or ""
    except Exception: return ""
    return h.lower().removeprefix("www.")
try: done=json.load(open("site_emails.json"))
except Exception: done={}
domains={}
for a in apps.values():
    d=dom(a["site"])
    if d and d not in done: domains.setdefault(d,a["site"])
SKIPHOST=("apple.com","facebook.com","instagram.com","twitter.com","x.com","youtube.com","google.com","linktr.ee","github.io","play.google.com")
CTX=ssl.create_default_context(); CTX.check_hostname=False; CTX.verify_mode=ssl.CERT_NONE
EM=re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,24}")
BAD=re.compile(r"\.(png|jpe?g|gif|svg|webp|css|js)$|example\.|sentry|wixpress|domain\.com|email\.com|yourcompany|@2x|u00|godaddy|cloudflare",re.I)
LINK=re.compile(r"""href=["']([^"'#]+)["']""",re.I)
KEY=re.compile(r"contact|iletisim|about|hakkimizda|press|media|partner|business|influenc|creator|collab|marketing|advertis|support|impressum|kontakt|company|team",re.I)
INF=re.compile(r"market|partner|business|biz|^bd|collab|influenc|creator|^ads?\b|advert|^ua|^pr\b|press|media|growth|brand|sponsor|affiliat|cooperat|publish|promo|kol|ugc|social|campaign",re.I)
def fetch(u):
    req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (Macintosh) SocialBoomResearch/1.0","Accept":"text/html"})
    with urllib.request.urlopen(req,timeout=8,context=CTX) as r:
        if "html" not in (r.headers.get("Content-Type") or "html"): return "",r.geturl()
        return r.read(600000).decode("utf-8","ignore"),r.geturl()
def cf_decode(h):
    k=int(h[:2],16); return "".join(chr(int(h[i:i+2],16)^k) for i in range(2,len(h),2))
def emails_in(html):
    found=set(EM.findall(urllib.parse.unquote(html.replace("&#64;","@").replace("[at]","@").replace("(at)","@"))))
    for h in re.findall(r'data-cfemail="([0-9a-f]+)"',html):
        try: found.add(cf_decode(h))
        except Exception: pass
    return {e.strip(".").lower() for e in found if not BAD.search(e) and len(e)<80}
def crawl(d,start):
    if any(d.endswith(s) for s in SKIPHOST): return d,{"general":[],"influencer":[],"pages":0}
    url=start if "://" in start else "https://"+start
    em=set(); pages=0; seen=set()
    try:
        html,final=fetch(url); pages+=1; em|=emails_in(html); seen.add(final)
        base=final; links=[]
        for l in LINK.findall(html):
            if l.startswith("mailto:"): em|=emails_in(l[7:]); continue
            full=urllib.parse.urljoin(base,l)
            if dom(full)==dom(base) and KEY.search(l) and full not in seen: links.append(full); seen.add(full)
        for guess in ("/contact","/about","/press","/business"):
            g=urllib.parse.urljoin(base,guess)
            if g not in seen and len(links)<6: links.append(g); seen.add(g)
        for l in links[:7]:
            try: h,_=fetch(l); pages+=1; em|=emails_in(h)
            except Exception: pass
    except Exception: pass
    inf=sorted(e for e in em if INF.search(e.split("@")[0]))
    return d,{"general":sorted(em-set(inf)),"influencer":inf,"pages":pages}
lock=threading.Lock(); n=0
with cf.ThreadPoolExecutor(48) as ex:
    for d,res in ex.map(lambda kv:crawl(*kv),domains.items()):
        with lock:
            done[d]=res; n+=1
            if n%200==0:
                json.dump(done,open("site_emails.json","w"),ensure_ascii=False); print(n,"/",len(domains),flush=True)
json.dump(done,open("site_emails.json","w"),ensure_ascii=False)
out={}
for i,a in apps.items():
    r=done.get(dom(a["site"]),{})
    out[i]={"site":a["site"],"seller":a["seller"],"general":r.get("general",[]),"influencer":r.get("influencer",[])}
json.dump(out,open("../app_contacts.json","w"),ensure_ascii=False,separators=(",",":"))
print("bitti:",sum(1 for v in out.values() if v["general"] or v["influencer"]),"uygulamada mail bulundu")
