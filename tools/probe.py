import json,os,subprocess,time,threading,sys
from concurrent.futures import ThreadPoolExecutor

BASE='/home/user/Doubao/chats/38460871300538882/Hunan-Telecom-IPTV/.work'
UDX="175.0.79.206:8888"
cand=json.load(open(BASE+'/merged-channels.json'))
import re
BAD=re.compile(r'信源检修|RM_SERVICE|未接收到|未知|测试|临时|敬请期待|^$')
cand={k:v for k,v in cand.items() if not BAD.search(k) and len(k)<=24}
tasks=[]
for n,c in sorted(cand.items()):
    addrs=[a for a,_ in sorted(c.items(),key=lambda x:-x[1])][:2]
    for a in addrs: tasks.append(a)
tasks=sorted(set(tasks))
res_path=BASE+'/results.json'
res=json.load(open(res_path)) if os.path.exists(res_path) else {}
todo=[t for t in tasks if t not in res]
print("总地址",len(tasks),"待测",len(todo),flush=True)
if not todo: sys.exit(0)

def probe(addr):
    f=BASE+'/p_%d_%d.ts'%(abs(hash(addr)),threading.get_ident())
    subprocess.run(["curl","-s","--noproxy","*","-m","6","-o",f,"http://%s/udp/%s"%(UDX,addr)],capture_output=True)
    ok=False
    if os.path.exists(f) and os.path.getsize(f)>=20000:
        ok=open(f,'rb').read(1)==b'\x47'
    try: os.remove(f)
    except OSError: pass
    return addr,ok

deadline=time.time()+235
with ThreadPoolExecutor(24) as ex:
    futs={ex.submit(probe,a):a for a in todo[:1400]}
    for fu in futs:
        if time.time()>deadline:
            break
        try:
            a,ok=fu.result(timeout=max(1,deadline-time.time()))
            res[a]=ok
        except Exception:
            pass
json.dump(res,open(res_path,'w'))
print("已测",len(res),"可播",sum(1 for v in res.values() if v),flush=True)
