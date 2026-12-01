import json,time,urllib.request,concurrent.futures as cf,os
H={"Content-Type":"application/json","Authorization":"Bearer x"}
def req(url,data=None):
    r=urllib.request.Request(url,json.dumps(data).encode() if data else None,H)
    return json.load(urllib.request.urlopen(r,timeout=60))
P=json.load(open("vprompts.json"))
def one(k):
    if os.path.exists(k+".mp4"): return k,"ya existe"
    t=req("https://api.kie.ai/api/v1/jobs/createTask",{"model":"kling-4.0/keyframe-to-video","input":{"prompt":P[k],"duration":3,"resolution":"720p","first_frame_url":open(k+".url").read().strip()}})
    if t.get("code")!=200: return k,"error "+str(t)
    tid=t["data"]["taskId"]
    while True:
        time.sleep(15)
        d=req("https://api.kie.ai/api/v1/jobs/recordInfo?taskId="+tid)["data"]
        if d["state"] in("success","fail"): break
    if d["state"]!="success": return k,"fallo "+str(d.get("failMsg"))
    u=json.loads(d["resultJson"])["resultUrls"][0]
    urllib.request.urlretrieve(u,k+".mp4"); return k,"ok"
b0=req("https://api.kie.ai/api/v1/chat/credit")["data"]
with cf.ThreadPoolExecutor(4) as ex:
    for k,s in ex.map(one,list(P)): print(k,s,flush=True)
b1=req("https://api.kie.ai/api/v1/chat/credit")["data"]
print("costo",round(b0-b1,2),"saldo",b1)
