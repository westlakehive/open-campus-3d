import json,numpy as np
meta=json.load(open(r'G:\workplace\westlake\yungu_blend_project\fix_iter14\work\base\blend_meta.json',encoding='utf-8'))
npz=np.load(r'G:\workplace\westlake\yungu_blend_project\fix_iter14\work\base\blend_meshes.npz')
o=[x for x in meta['objects'] if x['name']=='02 Terrain'][0]
v=npz[o['key']+'_v'].astype(float).copy(); t=npz[o['key']+'_t'].copy()
def stats(v,t,box):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    zr=np.maximum(np.maximum(a[:,2],b[:,2]),c[:,2])-np.minimum(np.minimum(a[:,2],b[:,2]),c[:,2])
    ar=0.5*np.linalg.norm(np.cross(b-a,c-a),axis=1); cen=(a+b+c)/3
    s=(cen[:,0]>box[0])&(cen[:,0]<box[2])&(cen[:,1]>box[1])&(cen[:,1]<box[3])
    return int((s&(zr>0.8)).sum()), float(ar[s&(zr>0.8)].sum()), zr[s].max()
box=(-200,150,-10,330); box1=(-140,264,-100,296)
print('base island',stats(v,t,box),'b15',stats(v,t,box1))
# teeth pass: bed verts in zr>0.8 triangles with a top vertex -> slope z
for it in range(6):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    zr=np.maximum(np.maximum(a[:,2],b[:,2]),c[:,2])-np.minimum(np.minimum(a[:,2],b[:,2]),c[:,2])
    cen=(a+b+c)/3
    s=(zr>0.8)&(cen[:,0]>box[0])&(cen[:,0]<box[2])&(cen[:,1]>box[1])&(cen[:,1]<box[3])
    tri=t[s]
    hi=(v[tri,2]>=-1.75).any(axis=1); lo=(v[tri,2]<=-3.1).any(axis=1)
    bad=tri[hi&lo]
    if len(bad)==0:
        print('iter',it,'no top+bed tris left'); break
    vids=np.unique(bad.ravel())
    bed=vids[v[vids,2]<=-3.1]
    v[bed,2]=-2.45
    print('iter',it,'teeth raised',len(bed),'->',stats(v,t,box)[:2])
print('after island',stats(v,t,box),'b15',stats(v,t,box1))
# remaining zr>0.8 triangles categories
a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
zr=np.maximum(np.maximum(a[:,2],b[:,2]),c[:,2])-np.minimum(np.minimum(a[:,2],b[:,2]),c[:,2])
cen=(a+b+c)/3
s=(zr>0.8)&(cen[:,0]>box[0])&(cen[:,0]<box[2])&(cen[:,1]>box[1])&(cen[:,1]<box[3])
rem=t[s]; print('remaining',len(rem))
for tri in rem[:12]:
    print('  ',np.round(v[tri,2],2).tolist())
