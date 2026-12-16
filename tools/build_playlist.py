import json,re
from collections import Counter,defaultdict
BASE='/home/user/Doubao/chats/38460871300538882/Hunan-Telecom-IPTV'
UDX="175.0.79.206:8888"
cand=json.load(open(BASE+'/.work/merged-channels.json'))
res=json.load(open(BASE+'/.work/results.json'))
scan2=json.load(open(BASE+'/.work/scan2.json'))
scan3=json.load(open(BASE+'/.work/scan3.json'))
BAD=re.compile(r'信源检修|RM_SERVICE|未接收到|未知|测试|临时|敬请期待|^$')
cand={k:v for k,v in cand.items() if not BAD.search(k) and len(k)<=24}

live=sorted(set(a for a,v in res.items() if v) | set(a for a,v in scan2.items() if v) | set(a for a,v in scan3.items() if v))
print("实测活地址",len(live))

NUMWORD={'综合':1,'财经':2,'综艺':3,'中文国际':4,'体育':5,'电影':6,'军事':7,'农业农村':17,'电视剧':8,
         '纪录':9,'科教':10,'戏曲':11,'社会与法':12,'新闻':13,'少儿':14,'音乐':15,'奥林匹克':16}
def canon(n):
    s=n.strip().replace('—','-').replace('－','-')
    s=re.sub(r'\s*\d+(\.\d+)?[MmPp]?\d*$','',s)
    s=re.sub(r'(高清|超清|标清|蓝光|HDR|4K|UHD|FHD|HD|SD)$','',s,flags=re.I)
    s=re.sub(r'\s*\d+(\.\d+)?$','',s).strip(' -')
    s=re.sub(r'(\d+)频道$',r'\1',s)
    if s.upper().startswith('CCTV'):
        tail=s[4:].lstrip('- ')
        if tail.upper() in ('NEWS','英语新闻'): return 'CGTN'
        if tail.startswith('4') and ('美' in tail or '中文国际' in tail): return 'CCTV4'
        if tail.startswith('5'): return 'CCTV5+'
        m=re.match(r'^(\d{1,2})(\+)?(.*)$',tail)
        if m:
            rest=m.group(3)
            for k,v in NUMWORD.items():
                if rest.startswith(k): return 'CCTV%d'%v
            return 'CCTV%d%s'%(int(m.group(1)),'+' if m.group(2) else '')
        return 'CCTV'+re.sub(r'^央视','',tail)
    if s.upper().startswith('CGTN'): return 'CGTN西语' if '西' in s else 'CGTN'
    return s
def grp(n):
    if re.match(r'^(CCTV|CGTN)',n,re.I): return '央视'
    if n.endswith('卫视'): return '卫视'
    if re.search(r'湖南|金鹰|潇湘|芒果|经视|都市|娱乐|电视剧|电影|公共|教育|爱晚|茶频道|快乐垂钓',n): return '湖南'
    return '地方'
ORDER=['央视','卫视','湖南','地方']

addr2names=defaultdict(set)
for n,v in cand.items():
    for a in v: addr2names[a].add(canon(n))

named=defaultdict(list); amb=[]
for a in live:
    ns=addr2names.get(a)
    if not ns: amb.append(a); continue
    if len(ns)==1: named[next(iter(ns))].append(a)
    else: amb.append(a)

print("命名一致频道",len(named),"歧义/未知地址",len(amb),dict(Counter(grp(n) for n in named)))

L=['#EXTM3U']
for g in ORDER:
    for n in sorted(named):
        if grp(n)!=g: continue
        L.append('#EXTINF:-1 tvg-name="%s" group-title="%s",%s'%(n,g,n))
        L.append('http://%s/udp/%s'%(UDX,named[n][0]))
        for alt in named[n][1:3]: L.append('# http://%s/udp/%s'%(UDX,alt))
open(BASE+'/playlist.m3u','w',encoding='utf-8').write('\n'.join(L)+'\n')

# 歧义/未知地址单独存档
U=['#EXTM3U']
for a in amb:
    U.append('#EXTINF:-1 tvg-name="%s" group-title="待确认",%s'%(a,a))
    U.append('http://%s/udp/%s'%(UDX,a))
open(BASE+'/unnamed.m3u','w',encoding='utf-8').write('\n'.join(U)+'\n')
open(BASE+'/live-addresses.txt','w').write('\n'.join(live)+'\n')
print("playlist",sum(1 for l in L if l.startswith('#EXTINF')),"unnamed",len(amb))

# 全量
agg=defaultdict(lambda:{'live':[],'all':[]})
for n,v in cand.items():
    cn=canon(n); addrs=[a for a,_ in sorted(v.items(),key=lambda x:-x[1])]
    agg[(grp(cn),cn)]['live']+=[a for a in addrs if a in live]
    agg[(grp(cn),cn)]['all']+=addrs
A=['#EXTM3U']
for g in ORDER:
    for (gg,cn),d in sorted(agg.items(),key=lambda x:x[0][1]):
        if gg!=g: continue
        lv=list(dict.fromkeys(d['live'])); al=list(dict.fromkeys(d['all']))
        if lv:
            A.append('#EXTINF:-1 tvg-name="%s" group-title="%s",%s'%(cn,g,cn)); A.append('http://%s/udp/%s'%(UDX,lv[0]))
        else:
            A.append('#EXTINF:-1 tvg-name="%s" group-title="%s",%s[未验证]'%(cn,g,cn)); A.append('rtp://%s'%al[0])
open(BASE+'/all.m3u','w',encoding='utf-8').write('\n'.join(A)+'\n')
print("all",sum(1 for l in A if l.startswith('#EXTINF')))
