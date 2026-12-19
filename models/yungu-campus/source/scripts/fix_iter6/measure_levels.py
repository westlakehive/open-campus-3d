# -*- coding: utf-8 -*-
import sys,json,numpy as np
sys.path.insert(0,r'G:\workplace\westlake\yungu_blend_project\fix_iter6\scripts')
from geo_common import *
from PIL import Image, ImageDraw
GX0,GY1,RES=-490.0,530.0,0.25
GW=int(round((530-GX0)/RES)); GH=int(round((530-(-470))/RES))
def ztop(workdir,objname,matfilter=None):
    meta=json.load(open(workdir+r'\blend_meta.json',encoding='utf-8')); npz=np.load(workdir+r'\blend_meshes.npz')
    o=[x for x in meta['objects'] if x['name']==objname][0]
    v=npz[o['key']+'_v'].astype(float); t=npz[o['key']+'_t']; tm=npz[o['key']+'_tm']
    if matfilter:
        keep=np.array([o['slots'][int(i)] in matfilter for i in tm]); t=t[keep]
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    n=np.cross(b-a,c-a); ar=0.5*np.linalg.norm(n,axis=1); nz=np.where(ar>1e-12,n[:,2]/(2*ar+1e-12),0)
    keep=(np.abs(nz)>0.3)
    im=Image.new('F',(GW,GH),-1000.0); d=ImageDraw.Draw(im)
    for i in np.nonzero(keep)[0]:
        pts2=[((v[vi,0]-GX0)/RES,(GY1-v[vi,1])/RES) for vi in t[i]]
        d.polygon(pts2,fill=float((a[i,2]+b[i,2]+c[i,2])/3))
    return np.array(im,dtype=np.float32)
pts=[('M01',-189.4,-223.6,0.0),('M02',-174.1,-234.2,-3.2),('M03',-249.0,-145.2,-2.2),('M04',-285.7,-26.7,-2.2),('M05',128.9,-366.4,0.75),('M06',-219.8,-206.2,-2.2),('M07',-101.3,-292.8,-2.2),('M08',-231.3,-151.0,-3.2)]
for tag,wd in (('base',r'G:\workplace\westlake\yungu_blend_project\fix_iter6\work\base'),('step01',r'G:\workplace\westlake\yungu_blend_project\fix_iter6\work\step01')):
    tz=ztop(wd,'02 Terrain')
    print(tag,'terrain z:', ' '.join('%s:%.2f'%(p[0], tz[int(round((GY1-p[2])/RES)), int(round((p[1]-GX0)/RES))]) for p in pts), flush=True)
