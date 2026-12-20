import json,numpy as np,math
def boundary(wd,tag,box):
    meta=json.load(open(wd+r'\blend_meta.json',encoding='utf-8')); npz=np.load(wd+r'\blend_meshes.npz')
    w=[o for o in meta['objects'] if o['name'].startswith('01 Water')][0]
    v=npz[w['key']+'_v'].astype(float); t=npz[w['key']+'_t']; tm=npz[w['key']+'_tm']
    wmi=[i for i,s in enumerate(w['slots']) if s=='water']
    wt=t[np.isin(tm,wmi)]
    a,b,c=v[wt[:,0]],v[wt[:,1]],v[wt[:,2]]
    cen=(a+b+c)/3
    inside=(cen[:,0]>box[0])&(cen[:,0]<box[2])&(cen[:,1]>box[1])&(cen[:,1]<box[3])
    tt=wt[inside]
    # boundary edges among these tris (edge used once)
    from collections import defaultdict
    ec=defaultdict(int)
    for tri in tt:
        for i in range(3):
            e=tuple(sorted((int(tri[i]),int(tri[(i+1)%3])))); ec[e]+=1
    be=[e for e,c in ec.items() if c==1]
    L=sum(float(np.linalg.norm(v[e[0]]-v[e[1]])) for e in be)
    pts=set()
    for e in be: pts.add(e[0]); pts.add(e[1])
    # count corners: boundary vertices where two boundary edges meet with angle>25deg
    adj=defaultdict(list)
    for e in be: adj[e[0]].append(e[1]); adj[e[1]].append(e[0])
    corners=0
    for k,nb in adj.items():
        if len(nb)!=2: continue
        p=v[k]; a1=v[nb[0]]-p; a2=v[nb[1]]-p
        cs=np.dot(a1,a2)/(np.linalg.norm(a1)*np.linalg.norm(a2)+1e-12)
        ang=math.degrees(math.acos(max(-1,min(1,cs))))
        if ang>25: corners+=1
    print(tag,'boundary edges',len(be),'verts',len(pts),'perimeter %.1f m'%L,'corners',corners)
B=( -190,-250,-158,-218)
B8=(-247,-167,-216,-135)
for tg,wd in (('base',r'G:\workplace\westlake\yungu_blend_project\fix_iter20\work\base'),('step01',r'G:\workplace\westlake\yungu_blend_project\fix_iter20\work\step01')):
    boundary(wd,tg+' M02',B); boundary(wd,tg+' M08',B8)
