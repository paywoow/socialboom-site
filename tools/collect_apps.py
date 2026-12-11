import json, re, urllib.request, concurrent.futures as cf
GENRES=["","6014","7001","7002","7003","7004","7005","7006","7009","7011","7012","7013","7014","7015","7016","7017","7018","7019","6016","6005","6008","6024","6017","6012","6011","6015","6013","6007","6002","6023","6003","6000","6018","6020","6010","6009","6006","6004","6001","6027","6026"]
TYPES=["topgrossingapplications","topfreeapplications","toppaidapplications"]
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=30) as r: return json.load(r)
def chart(t,g):
    u=f"https://itunes.apple.com/tr/rss/{t}/limit=100"+(f"/genre={g}" if g else "")+"/json"
    try:
        e=get(u)["feed"].get("entry",[]); e=e if isinstance(e,list) else [e]
        return [x["id"]["attributes"]["im:id"] for x in e]
    except Exception: return []
ids=set()
with cf.ThreadPoolExecutor(12) as ex:
    for r in ex.map(lambda a:chart(*a),[(t,g) for t in TYPES for g in GENRES]): ids.update(r)
ids=sorted(ids); apps={}
def look(chunk):
    for _ in range(3):
        try: return get("https://itunes.apple.com/lookup?country=tr&entity=software&id="+",".join(chunk))["results"]
        except Exception: pass
    return []
with cf.ThreadPoolExecutor(6) as ex:
    for res in ex.map(look,[ids[i:i+40] for i in range(0,len(ids),40)]):
        for r in res:
            apps[str(r["trackId"])]={"name":r.get("trackName"),"seller":r.get("sellerName"),"site":r.get("sellerUrl") or ""}
print(len(ids),"ids")
json.dump(apps,open("apps_raw.json","w"),ensure_ascii=False)
sites={a["site"] for a in apps.values() if a["site"]}
print(len(apps),"apps,",len(sites),"sites,",sum(1 for a in apps.values() if not a["site"]),"without site")
