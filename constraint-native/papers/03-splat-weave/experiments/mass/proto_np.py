import numpy as np, math, json, time
rng=np.random.default_rng(20261227); res={}
# 1 lattice
N=1_000_000; x=rng.standard_normal((N,2))*3
def a2_quant(p,delta):
    a=delta*math.sqrt(2/math.sqrt(3))
    u=p[:,0]/a-p[:,1]/(a*math.sqrt(3)); v=2*p[:,1]/(a*math.sqrt(3))
    best=None;bestd=None
    for du in (0,1):
        for dv in (0,1):
            iu=np.floor(u)+du; iv=np.floor(v)+dv
            cand=np.stack([a*(iu+iv/2),a*(math.sqrt(3)/2)*iv],1)
            d=((p-cand)**2).sum(1)
            if bestd is None: best,bestd=cand,d
            else:
                m=d<bestd; best[m]=cand[m]; bestd=np.minimum(bestd,d)
    return best
for delta in (0.5,0.25,0.125):
    t=time.time(); q=np.round(x/delta)*delta; ms=((x-q)**2).sum(1).mean(); ts=time.time()-t
    t=time.time(); qa=a2_quant(x,delta); ma=((x-qa)**2).sum(1).mean(); ta=time.time()-t
    res[f'lattice_{delta}']=dict(mse_square=float(ms),mse_A2=float(ma),reduction_pct=float(100*(1-ma/ms)),
        gain_dB=float(10*math.log10(ms/ma)),t_square_s=ts,t_A2_s=ta)
    print(delta,res[f'lattice_{delta}'])
# also 3D: A2 x Z (hexagonal prism) vs cubic, equal density; and D3/FCC-ish via A3* not implemented
x3=rng.standard_normal((N,3))*3
for delta in (0.5,0.25):
    q=np.round(x3/delta)*delta; ms=((x3-q)**2).sum(1).mean()
    qa=np.empty_like(x3); qa[:,:2]=a2_quant(x3[:,:2],delta); qa[:,2]=np.round(x3[:,2]/delta)*delta
    ma=((x3-qa)**2).sum(1).mean()
    res[f'lattice3d_A2xZ_{delta}']=dict(mse_cube=float(ms),mse_A2xZ=float(ma),reduction_pct=float(100*(1-ma/ms)),gain_dB=float(10*math.log10(ms/ma)))
    print('3d',delta,res[f'lattice3d_A2xZ_{delta}'])
# 2 render
H=W=96; M=8000
pos=rng.random((M,2))*W; depth=rng.random(M)
scale=np.exp(rng.standard_normal((M,2))*0.7+0.7); ang=rng.random(M)*math.pi
col=rng.random((M,3)); op=1/(1+np.exp(-(rng.standard_normal(M)*1.5-0.5)))*0.6
ys,xs=np.meshgrid(np.arange(H,dtype=float),np.arange(W,dtype=float),indexing='ij')
pix=np.stack([xs.ravel(),ys.ravel()],1)
def render(pos,op):
    o=np.argsort(depth); P,S,A,C,O=pos[o],scale[o],ang[o],col[o],op[o]
    img=np.zeros((H*W,3)); T=np.ones(H*W); ca,sa=np.cos(A),np.sin(A)
    for i in range(0,M,1000):
        d=pix[None]-P[i:i+1000,None]
        lx=ca[i:i+1000,None]*d[:,:,0]+sa[i:i+1000,None]*d[:,:,1]
        ly=-sa[i:i+1000,None]*d[:,:,0]+ca[i:i+1000,None]*d[:,:,1]
        g=np.exp(-0.5*((lx/S[i:i+1000,None,0])**2+(ly/S[i:i+1000,None,1])**2))
        a=np.minimum(O[i:i+1000,None]*g,0.99)
        Tc=np.cumprod(1-a,0); Tp=np.vstack([np.ones(H*W),Tc[:-1]])
        img+=T[:,None]*((a*Tp).T@C[i:i+1000]); T*=Tc[-1]
    return img
t=time.time(); ref=render(pos,op); res['render_cpu_s']=time.time()-t
def psnr(a): return float(10*math.log10(1/max(((a-ref)**2).mean(),1e-12)))
print('render',res['render_cpu_s'])
for delta in (2.,1.,.5):
    ps=psnr(render(np.round(pos/delta)*delta,op)); pa=psnr(render(a2_quant(pos,delta),op))
    res[f'posquant_{delta}']=dict(psnr_square=ps,psnr_A2=pa,gain_dB=pa-ps); print('posq',delta,ps,pa)
mass=op*scale[:,0]*scale[:,1]
for frac in (0.5,0.25):
    k=int(M*frac)
    for name,score in [('opacity',op),('mass',mass),('random',rng.random(M))]:
        keep=np.argpartition(-score,k)[:k]; op2=np.zeros(M); op2[keep]=op[keep]
        res[f'prune_keep{frac}_{name}']=psnr(render(pos,op2)); print('prune',frac,name,res[f'prune_keep{frac}_{name}'])
# deadband: drop splats with mass below percentile-equivalent thresholds, report count kept
for thr in (0.05,0.1,0.2):
    op2=np.where(mass>thr,op,0); res[f'deadband_mass>{thr}']=dict(kept=int((mass>thr).sum()),psnr=psnr(render(pos,op2)))
    print('deadband',thr,res[f'deadband_mass>{thr}'])
# 3 rotor drift
c,s=63/65,16/65
for dt in (np.float32,np.float64):
    R=np.array([[c,-s],[s,c]],dtype=dt); A=np.eye(2,dtype=dt)
    for _ in range(1_000_000): A=R@A
    exact=(1_000_000*math.atan2(s,c))%(2*math.pi); fa=math.atan2(float(A[1,0]),float(A[0,0]))%(2*math.pi)
    dang=abs((exact-fa+math.pi)%(2*math.pi)-math.pi)
    res[f'rotor_{dt.__name__}_1e6']=dict(orth_err=float(np.linalg.norm(A.T@A-np.eye(2))),det=float(np.linalg.det(A.astype(float))),angle_err_rad=float(dang))
    print(dt,res[f'rotor_{dt.__name__}_1e6'])
res['rotor_exact_i128_max_steps_65denom']=math.log(3.4e38)/math.log(65)
print(json.dumps(res,indent=1))
open('results.json','w').write(json.dumps(res,indent=1))
