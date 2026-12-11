import json, re, time, html, subprocess, urllib.request
root="/Users/feyzasenyurt/Desktop/socialboom-site/"
ids=json.loads(subprocess.run(["node","-e","""
const vm=require('vm'),fs=require('fs');const c={window:{}};for(const f of ['app_contacts.js','charts_tr.js'])vm.runInNewContext(fs.readFileSync('%s'+f,'utf8'),c);
const A=c.window.APP_CONTACTS,L=c.window.CHARTS_TR.lists;const s=new Set();for(const rows of Object.values(L))rows.forEach(a=>{if(A[a[0]]&&(process.argv[1]==='all'?(A[a[0]].influencer.length||A[a[0]].general.length):A[a[0]].influencer.length))s.add(a[0])});console.log(JSON.stringify([...s]))"""%root,"all" if __import__("sys").argv[1:]==["all"] else "inf"],capture_output=True,text=True).stdout)
src=open(root+"app_metrics.js").read(); M=json.loads(src[src.index("{"):src.rindex("}")+1])
UA={"User-Agent":"SocialBoomResearch/1.0 (+https://socialboom.co)"}
def text(i):
    h=urllib.request.urlopen(urllib.request.Request(f"https://appgoblin.info/apps/{i}",headers=UA),timeout=25).read().decode("utf-8","ignore")
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S); t=html.unescape(re.sub(r'<[^>]+>',' ',t)); return re.sub(r'\s+',' ',t)
ok=0
done_ids={k for k,v in M.items() if "appgoblin" in v.get("src","")}
ids=[i for i in ids if i not in done_ids]
print("taranacak:",len(ids),flush=True)
for n,i in enumerate(ids,1):
    try:
        t=text(i)
        rev=re.search(r'(\$[\d.,]+[KMB]?\+?)\s*monthly revenue',t)
        dl=re.search(r'Install Trends.*?Monthly\s*\+?([\d.,]+[KMB]?)',t)
        mau=re.search(r'([\d.,]+[KMB]?)\s*monthly active users',t)
        if (rev or dl) and "appgoblin" not in M.get(i,{}).get("src","appgoblin"):
            continue
        if rev or dl:
            e=M.get(i,{}); 
            if dl: e["dl"]="~"+dl.group(1)
            if rev: e["rev"]="~"+rev.group(1)
            e["note"]="AppGoblin tahmini"+(" · MAU "+mau.group(1) if mau else "")+" · "+time.strftime("%Y-%m")
            e["src"]=f"https://appgoblin.info/apps/{i}"; M[i]=e; ok+=1
    except Exception: pass
    if n%25==0 or n==len(ids):
        open(root+"app_metrics.js","w").write("window.APP_METRICS="+json.dumps(M,ensure_ascii=False)+";")
        print(n,"/",len(ids),"| veri bulunan:",ok,flush=True)
    time.sleep(2)
