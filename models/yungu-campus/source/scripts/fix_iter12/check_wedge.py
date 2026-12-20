import sys,json,numpy as np
sys.path.insert(0,r'G:\workplace\westlake\yungu_blend_project\fix_iter12\scripts')
import fix_metrics as FM
def check(wd,tag,box,bottom,mat):
    st=FM.State(wd); o,v,t,tm=st.obj('03 Streets and paths'); sl=o['slots']
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    nn=np.cross(b-a,c-a); ar=0.5*np.linalg.norm(nn,axis=1)
    cen=(a+b+c)/3
    s=(tm==sl.index('stone'))&(cen[:,0]>box[0])&(cen[:,0]<box[2])&(cen[:,1]>box[1])&(cen[:,1]<box[3])&(v[t][:,:,2].min(axis=1)>bottom+0.02)
    vs=np.unique(t[s]); P=v[vs]
    m=sl.index(mat); tt=t[tm==m]; nz=nn/(2*ar+1e-12)[:,None]; keep=nz[tm==m][:,2]>0.5
    rt=[(v[tri[0]],v[tri[1]],v[tri[2]]) for tri in tt[keep] if not (v[tri[0],0]<box[0]-3 or v[tri[0],0]>box[2]+3 or v[tri[0],1]<box[1]-3 or v[tri[0],1]>box[3]+3)]
    R=np.array(rt); A=R[:,0]; B=R[:,1]; C=R[:,2]
    d=(B[:,1]-C[:,1])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,1]-C[:,1])
    def rz(px,py):
        u=((B[:,1]-C[:,1])*(px-C[:,0])+(C[:,0]-B[:,0])*(py-C[:,1]))/d
        vv=((C[:,1]-A[:,1])*(px-C[:,0])+(A[:,0]-C[:,0])*(py-C[:,1]))/d
        w=1-u-vv
        ins=(u>=-1e-9)&(vv>=-1e-9)&(w>=-1e-9)
        if ins.any():
            k=int(np.nonzero(ins)[0][0]); return float(u[k]*A[k,2]+vv[k]*B[k,2]+w[k]*C[k,2])
        dist=(A[:,0]+B[:,0]+C[:,0])/3-px; disty=(A[:,1]+B[:,1]+C[:,1])/3-py
        k=int(np.argmin(dist*dist+disty*disty))
        uu=min(1,max(0,u[k])); v2=min(1,max(0,vv[k])); ww=max(0,1-uu-v2); ss=uu+v2+ww
        return float((uu*A[k,2]+v2*B[k,2]+ww*C[k,2])/ss)
    diffs=np.array([rz(float(p[0]),float(p[1]))-p[2] for p in P])
    print(tag,'n',len(diffs),'min %.3f med %.3f max %.3f | |d|<=0.03: %.1f%% | >0.05: %d | <-0.05: %d'%(diffs.min(),np.median(diffs),diffs.max(),100*np.mean(np.abs(diffs)<=0.03),int((diffs>0.05).sum()),int((diffs<-0.05).sum())))
base=r'G:\workplace\westlake\yungu_blend_project\fix_iter12\work\base'
check(base,'base M02',(-177.8,-236.0,-167.8,-231.8),-1.59,'red')
check(r'G:\workplace\westlake\yungu_blend_project\fix_iter12\work\step01','new  M02',(-177.8,-236.0,-167.8,-231.8),-1.59,'red')
check(base,'base M08',(-237.5,-158.0,-229.4,-145.8),-2.75,'asphalt')
check(r'G:\workplace\westlake\yungu_blend_project\fix_iter12\work\step02','new  M08',(-237.5,-158.0,-229.4,-145.8),-2.75,'asphalt')
