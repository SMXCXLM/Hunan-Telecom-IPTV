import subprocess,sys

def fetch(addr,seconds=6):
    url="http://175.0.79.206:8888/udp/%s"%addr
    out=subprocess.run(["curl","-s","--noproxy","*","-m",str(seconds),url],capture_output=True).stdout
    return out

def parse_sdt(data):
    # TS packets 188 bytes
    res=[]
    for i in range(0,len(data)-188,188):
        p=data[i:i+188]
        if p[0]!=0x47: continue
        pid=((p[1]&0x1f)<<8)|p[2]
        if pid!=0x11: continue
        pusi=(p[1]&0x40)>>6
        afc=(p[3]&0x30)>>4
        off=4
        if afc in (2,3): off+=1+p[4]
        if afc in (0,1): continue
        if pusi: off+=1+p[off]
        sec=p[off:]
        if len(sec)<11: continue
        # table_id 0x42 SDT actual
        if sec[0]!=0x42: continue
        sec_len=((sec[1]&0x0f)<<8)|sec[2]
        body=sec[8:3+sec_len-4]
        j=0
        while j+5<=len(body):
            sid=(body[j]<<8)|body[j+1]
            loop_len=((body[j+3]&0x0f)<<8)|body[j+4]
            d=body[j+5:j+5+loop_len]
            k=0
            while k+2<=len(d):
                dtag=d[k]; dlen=d[k+1]; desc=d[k+2:k+2+dlen]
                if dtag==0x48 and len(desc)>=3:
                    sl=desc[1]
                    name=desc[2:2+sl].decode('utf-8','ignore')
                    rest=desc[2+sl:]
                    prov=''
                    if rest:
                        pl=rest[0]; prov=rest[1:1+pl].decode('utf-8','ignore')
                    res.append((sid,name,prov))
                k+=2+dlen
            j+=5+loop_len
    return res

for addr in sys.argv[1:]:
    data=fetch(addr)
    print(addr,len(data),parse_sdt(data)[:4])
