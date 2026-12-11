import json, re, urllib.request, concurrent.futures as cf, datetime
src=open("../admin.html").read()
genres=re.findall(r'<option value="(\d*)">',src.split('id="chGenre"')[1].split('</select>')[0])
UA={"User-Agent":"Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
def http(u,t=30):
    for _ in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read().decode("utf-8","ignore")
        except Exception: pass
    return ""
def rss(t,g):
    try:
        e=json.loads(http(f"https://itunes.apple.com/tr/rss/{t}/limit=100"+(f"/genre={g}" if g else "")+"/json"))["feed"].get("entry",[])
        e=e if isinstance(e,list) else [e]
        return [[x["id"]["attributes"]["im:id"],x["im:name"]["label"],x["im:artist"]["label"],x["category"]["attributes"]["label"],(x["im:price"]["label"] if float(x["im:price"]["attributes"]["amount"])>0 else ""),x["im:image"][0]["label"],(x["link"]["attributes"]["href"] if isinstance(x["link"],dict) else x["id"]["label"])] for x in e]
    except Exception: return []
def web(g):
    h=http(f"https://apps.apple.com/tr/charts/iphone/x/{g or 36}")
    first=[]
    for m in re.finditer(r'/id(\d{6,})',h):
        if m.group(1) not in first: first.append(m.group(1))
    rem=[re.findall(r'"id":"(\d+)"',m.group(1)) for m in re.finditer(r'"nextPage":\{"remainingContent":\[(.*?)\]',h)]
    if len(rem)<2: return [],[]
    return first[:25]+rem[0], first[25:50]+rem[1]
data={}; webids={}
def job(g):
    return g, rss("topfreeapplications",g), rss("toppaidapplications",g), rss("topgrossingapplications",g), web(g)
with cf.ThreadPoolExecutor(6) as ex:
    for g,fr,pd,gr,(wf,wp) in ex.map(job,genres):
        data[f"topgrossingapplications|{g}"]=gr
        for key,rows,w in (("topfreeapplications",fr,wf),("toppaidapplications",pd,wp)):
            have={r[0] for r in rows}; extra=[i for i in w[len(rows):] if i not in have] if len(w)>len(rows) else []
            data[f"{key}|{g}"]=rows; webids[f"{key}|{g}"]=extra
need=sorted({i for v in webids.values() for i in v})
meta={}
def look(ch):
    try: return json.loads(http("https://itunes.apple.com/lookup?country=tr&entity=software&id="+",".join(ch)))["results"]
    except Exception: return []
with cf.ThreadPoolExecutor(6) as ex:
    for res in ex.map(look,[need[i:i+40] for i in range(0,len(need),40)]):
        for r in res: meta[str(r["trackId"])]=r
for k,extra in webids.items():
    for i in extra:
        r=meta.get(i)
        if r: data[k].append([i,r.get("trackName",""),r.get("artistName",""),r.get("primaryGenreName",""),(r.get("formattedPrice","") if r.get("price",0)>0 else ""),r.get("artworkUrl60") or r.get("artworkUrl100",""),r.get("trackViewUrl","")])
apps=json.load(open("apps_raw.json")); added=0
for i,r in meta.items():
    if i not in apps: apps[i]={"name":r.get("trackName"),"seller":r.get("sellerName") or r.get("artistName"),"site":r.get("sellerUrl") or ""}; added+=1
json.dump(apps,open("apps_raw.json","w"),ensure_ascii=False)
open("../charts_tr.js","w").write("window.CHARTS_TR="+json.dumps({"date":datetime.date.today().isoformat(),"lists":data},ensure_ascii=False,separators=(",",":"))+";")
lens=[len(v) for k,v in data.items() if not k.startswith("topgross")]
print(len(data),"liste; ucretsiz/ucretli ort. uzunluk:",sum(lens)//len(lens),"; yeni uygulama:",added)
