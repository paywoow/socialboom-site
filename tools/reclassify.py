import json, re
INF=re.compile(r"(^|[._\-])(marketing|partner(s|ship)?|business|biz|bizdev|bd|collab(oration)?|influenc\w*|creator(s)?|ads|advertis\w*|ua|pr|press|media|growth|brand(s|ing)?|sponsor\w*|affiliate(s)?|cooperat\w*|publishing|promo\w*|kol|ugc|social|campaign(s)?|communication(s)?)([._\-0-9]|$)",re.I)
def is_inf(e):
    local,dom=e.split("@",1)
    if dom.endswith("kep.tr"): return False
    return bool(INF.search(local)) or "influenc" in local or "collab" in local
def fix(r):
    allm=sorted(set(r.get("general",[]))|set(r.get("influencer",[])))
    inf=[e for e in allm if is_inf(e)]
    r["influencer"]=inf; r["general"]=[e for e in allm if e not in inf]
for f in ("site_emails.json","../app_contacts.json"):
    d=json.load(open(f)); [fix(v) for v in d.values()]; json.dump(d,open(f,"w"),ensure_ascii=False,separators=(",",":"))
d=json.load(open("../app_contacts.json"))
open("../app_contacts.js","w").write("window.APP_CONTACTS="+json.dumps(d,ensure_ascii=False,separators=(",",":"))+";")
print("influencer mailli uygulama:",sum(1 for v in d.values() if v["influencer"]))
