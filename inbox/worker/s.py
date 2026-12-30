import os,sys,json,time,subprocess as P
U="https://mwpwvmxkkdhmkjxppqsl.supabase.co/functions/v1/rt";K=os.environ["SNS_KEY"];a=sys.argv
def c(o):
    r=P.run(["curl","-sS","-m","60","-X","POST",U,"-H","content-type: application/json","--data-binary","@-"],input=json.dumps({**o,"key":K}),capture_output=True,text=True)
    try:return json.loads(r.stdout)
    except Exception:return {"error":r.stdout[:200]+r.stderr[:200]}
if a[1]=="next":
    end=time.time()+int(a[2]);n=0
    while 1:
        r=c({"action":"next"});n=n+1 if "error" in r else 0
        if r.get("kind") not in(None,"none") or n>4 or time.time()>end:break
        time.sleep(3)
    print(json.dumps(r,ensure_ascii=False))
elif a[1] in("get","put"):
    u=c({"action":a[1],"path":a[2]}).get("url") or sys.exit("path")
    sys.exit(P.run(["curl","-sS","-f","-m","600"]+(["-o",a[3],u] if a[1]=="get" else ["-T",a[3],"-H","content-type: "+{"mp4":"video/mp4","jpg":"image/jpeg","png":"image/png","gif":"image/gif"}[a[3].split(".")[-1]],u])).returncode)
else:print(c({**(json.load(open(a[2])) if len(a)>2 else {}),"action":a[1]}))
