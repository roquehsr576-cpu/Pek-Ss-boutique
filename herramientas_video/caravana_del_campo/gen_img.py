import json,sys,time,urllib.request
def post(url,data):
    r=urllib.request.Request(url,json.dumps(data).encode(),{"Content-Type":"application/json","Authorization":"Bearer x"})
    return json.load(urllib.request.urlopen(r,timeout=60))
def get(url):
    r=urllib.request.Request(url,headers={"Authorization":"Bearer x"})
    return json.load(urllib.request.urlopen(r,timeout=60))
name,prompt=sys.argv[1],sys.argv[2]
t=post("https://api.kie.ai/api/v1/jobs/createTask",{"model":"google/nano-banana","input":{"prompt":prompt,"output_format":"png","image_size":"9:16"}})
tid=t["data"]["taskId"]; print("task",tid,flush=True)
while True:
    time.sleep(6)
    d=get("https://api.kie.ai/api/v1/jobs/recordInfo?taskId="+tid)["data"]
    if d["state"] in("success","fail"): break
print(d["state"],d.get("failMsg"))
if d["state"]=="success":
    u=json.loads(d["resultJson"])["resultUrls"][0]; print(u)
    urllib.request.urlretrieve(u,name+".png"); open(name+".url","w").write(u)
