import json, re, subprocess, tempfile, shutil, urllib.parse, concurrent.futures as cf, threading, sys
sys.path.insert(0,".")
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
apps=json.load(open("apps_raw.json")); done=json.load(open("site_emails.json"))
try: deep=json.load(open("deep_done.json"))
except Exception: deep={}
EM=re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,24}")
BAD=re.compile(r"\.(png|jpe?g|gif|svg|webp|css|js)$|example\.|sentry|wixpress|domain\.com|email\.com|yourcompany|@2x|u00|godaddy|cloudflare|\.wix|w3\.org|schema\.org",re.I)
A=re.compile(r"""<a\b[^>]*href=["']([^"'#]+)["'][^>]*>(.*?)</a>""",re.I|re.S)
KEY=re.compile(r"contact|iletisim|iletişim|about|hakk|press|media|partner|business|influenc|creator|collab|marketing|advertis|impressum|kontakt|company|reach|connect|support|cooperat|work.with",re.I)
INF=re.compile(r"market|partner|business|biz|^bd\b|collab|influenc|creator|^ads?\b|advert|^ua\b|^pr\b|press|media|growth|brand|sponsor|affiliat|cooperat|publish|promo|kol|ugc|social|campaign|communic",re.I)
def dom(u):
    try: return (urllib.parse.urlparse(u if "://" in u else "http://"+u).hostname or "").lower().removeprefix("www.")
    except Exception: return ""
def render(url):
    d=tempfile.mkdtemp()
    try:
        r=subprocess.run([CHROME,"--headless=new","--disable-gpu","--no-first-run","--no-default-browser-check","--mute-audio","--user-data-dir="+d,"--virtual-time-budget=6000","--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36","--dump-dom",url],capture_output=True,timeout=40)
        return r.stdout.decode("utf-8","ignore")
    except Exception: return ""
    finally: shutil.rmtree(d,ignore_errors=True)
def emails(h):
    h=urllib.parse.unquote(h.replace("&#64;","@").replace("[at]","@").replace("(at)","@").replace(" at ","@") if False else h.replace("&#64;","@").replace("[at]","@").replace("(at)","@"))
    out=set()
    for e in EM.findall(h):
        e=e.strip(".").lower()
        if not BAD.search(e) and len(e)<80: out.add(e)
    for x in re.findall(r'data-cfemail="([0-9a-f]+)"',h):
        try: k=int(x[:2],16); out.add("".join(chr(int(x[i:i+2],16)^k) for i in range(2,len(x),2)).lower())
        except Exception: pass
    return out
def crawl(d,site):
    url=site if "://" in site else "https://"+site
    home=render(url); em=emails(home); seen={url}; links=[]
    for href,txt in A.findall(home):
        if href.startswith("mailto:"): em|=emails(href[7:]); continue
        full=urllib.parse.urljoin(url,href)
        if dom(full)==d and (KEY.search(href) or KEY.search(re.sub("<[^>]+>","",txt))) and full not in seen: links.append(full); seen.add(full)
    for g in ("/contact","/contact-us","/about","/business"):
        full=urllib.parse.urljoin(url,g)
        if full not in seen: links.append(full); seen.add(full)
    for l in links[:5]:
        if len(em)>=1 and any(INF.search(e.split("@")[0]) for e in em): break
        em|=emails(render(l))
    inf=sorted(e for e in em if INF.search(e.split("@")[0]))
    return d,{"general":sorted(em-set(inf)),"influencer":inf,"deep":True}
SKIP=("apple.com","facebook.com","instagram.com","twitter.com","x.com","youtube.com","google.com","linktr.ee","github.io")
site_for={}
for a in apps.values():
    d=dom(a["site"])
    if d and d not in site_for: site_for[d]=a["site"]
todo=[(d,site_for[d]) for d,v in done.items() if not v["general"] and not v["influencer"] and d not in deep and d in site_for and not d.endswith(SKIP)]
print("taranacak:",len(todo),flush=True)
lock=threading.Lock(); n=0
with cf.ThreadPoolExecutor(10) as ex:
    for d,res in ex.map(lambda t:crawl(*t),todo):
        with lock:
            deep[d]=res; n+=1
            if res["general"] or res["influencer"]: done[d]=res
            if n%50==0:
                json.dump(deep,open("deep_done.json","w")); json.dump(done,open("site_emails.json","w"),ensure_ascii=False)
                print(n,"/",len(todo),"| yeni bulunan:",sum(1 for v in deep.values() if v["general"] or v["influencer"]),flush=True)
json.dump(deep,open("deep_done.json","w")); json.dump(done,open("site_emails.json","w"),ensure_ascii=False)
out={}
for i,a in apps.items():
    r=done.get(dom(a["site"]),{})
    out[i]={"site":a["site"],"seller":a["seller"],"general":r.get("general",[]),"influencer":r.get("influencer",[])}
json.dump(out,open("../app_contacts.json","w"),ensure_ascii=False,separators=(",",":"))
open("../app_contacts.js","w").write("window.APP_CONTACTS="+json.dumps(out,ensure_ascii=False,separators=(",",":"))+";")
print("bitti:",sum(1 for v in out.values() if v["general"] or v["influencer"]),"uygulamada mail var;",sum(1 for v in out.values() if v["influencer"]),"influencer",flush=True)
