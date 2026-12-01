import json,sys,time,urllib.request
def req(url,data=None):
    r=urllib.request.Request(url,json.dumps(data).encode() if data else None,{"Content-Type":"application/json","Authorization":"Bearer x"})
    return json.load(urllib.request.urlopen(r,timeout=60))
bal=lambda: req("https://api.kie.ai/api/v1/chat/credit")["data"]
name,img,prompt=sys.argv[1],sys.argv[2],sys.argv[3]
dur=int(sys.argv[4]) if len(sys.argv)>4 else 5
b0=bal()
t=req("https://api.kie.ai/api/v1/jobs/createTask",{"model":"kling-4.0/keyframe-to-video","input":{"prompt":prompt,"duration":dur,"resolution":"720p","first_frame_url":img}})
if t.get("code")!=200: print(t); sys.exit(1)
tid=t["data"]["taskId"]; print("task",tid,flush=True)
while True:
    time.sleep(10)
    d=req("https://api.kie.ai/api/v1/jobs/recordInfo?taskId="+tid)["data"]
    if d["state"] in("success","fail"): break
print(d["state"],d.get("failMsg"))
if d["state"]=="success":
    u=json.loads(d["resultJson"])["resultUrls"][0]; print(u)
    urllib.request.urlretrieve(u,name+".mp4")
print("costo",round(b0-bal(),2),"saldo",bal())
