import subprocess,os,threading,json
from concurrent.futures import ThreadPoolExecutor
BASE='/home/user/Doubao/chats/38460871300538882/Hunan-Telecom-IPTV/.work'
UDX="175.0.79.206:8888"
def probe(a):
    f=BASE+'/s_%d_%d.ts'%(abs(hash(a)),threading.get_ident())
    subprocess.run(["curl","-s","--noproxy","*","-m","6","-o",f,"http://%s/udp/%s"%(UDX,a)],capture_output=True)
    ok=False
    if os.path.exists(f) and os.path.getsize(f)>=20000: ok=open(f,'rb').read(1)==b'\x47'
    try: os.remove(f)
    except OSError: pass
    return a,ok
addrs=["239.76.%d.%d:1234"%(blk,i) for blk in (245,246,248) for i in range(1,255)]
res=dict(ThreadPoolExecutor(28).map(probe,addrs))
live=sorted(k for k,v in res.items() if v)
print("活地址",len(live))
json.dump(res,open(BASE+'/scan3.json','w'))
print(live[:40])
