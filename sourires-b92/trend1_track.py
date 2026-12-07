# Trend 1: one continuous tele tracking shot, vertical crop that follows the two B92 (orange) rowers.
import cv2, numpy as np, subprocess, sys
from faces import DET
SRC='eff/C4970_full.mp4'; T0,T1=1.0,11.0; SP=0.8; FPS=30
W0,H0=3840,2160
def frame(t,W=1280):
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',SRC,'-frames:v','1','-vf',f'scale={W}:-2,format=bgr24','-f','image2pipe','-vcodec','png','-'],capture_output=True)
    return cv2.imdecode(np.frombuffer(p.stdout,np.uint8),1)
ts=np.arange(T0,T1+0.01,0.25); allf=[]
for t in ts:
    im=frame(t); h,w=im.shape[:2]; DET.setInputSize((w,h)); _,f=DET.detect(im)
    allf.append([] if f is None else [((r[0]+r[2]/2)/w,(r[1]+r[3]/2)/h,r[3]/h) for r in f if r[3]/h>0.05])
k0=int(np.argmin(abs(ts-4.0)))
seed=max(allf[k0],key=lambda q:q[0])          # right-most well-sized face = bow seat, orange B92 jersey
pts=[None]*len(ts); pts[k0]=seed
for rng in (range(k0+1,len(ts)),range(k0-1,-1,-1)):
    prev=seed
    for i in rng:
        if not allf[i]: continue
        p=min(allf[i],key=lambda q:abs(q[0]-prev[0])+abs(q[1]-prev[1]))
        if abs(p[0]-prev[0])<0.07: pts[i]=p; prev=p
good=[i for i,p in enumerate(pts) if p]
A=np.array([pts[i] for i in good]); tg=ts[good]
print('detections',len(good),'/',len(ts))
# interpolate + heavy smoothing so the virtual camera moves like a real operator
def sm(y,k=14):
    y=np.interp(ts,tg,y); pad=np.pad(y,k,mode='edge'); return np.convolve(pad,np.ones(2*k+1)/(2*k+1),'same')[k:-k]
cx,cy,fh=sm(A[:,0]),sm(A[:,1]),sm(A[:,2])
ch=np.clip(fh*9.0,0.80,1.0)        # crop height as fraction of frame (faces ~1/7 of height)
# piecewise crop expressions sampled every 0.25 s of SOURCE time -> output time = (t-T0)/SP
def expr(vals):
    e=f'{vals[-1]:.4f}'
    for i in range(len(ts)-2,-1,-1):
        to=(ts[i]-T0)/SP; t1=(ts[i+1]-T0)/SP
        e=f"if(lt(t,{t1:.3f}),{vals[i]:.4f}+({vals[i+1]:.4f}-{vals[i]:.4f})*(t-{to:.3f})/{t1-to:.3f},{e})"
    return e
H=[c*H0 for c in ch]; Wc=[h*9/16 for h in H]
X=[min(max(x*W0-0.62*w,0),W0-w) for x,w in zip(cx,Wc)]
Y=[min(max(y*H0-0.30*h,0),H0-h) for y,h in zip(cy,H)]
open('track_expr.txt','w').write('\n'.join([expr(Wc),expr(H),expr(X),expr(Y)]))
for i in range(0,len(ts),8): print(f't={ts[i]:.2f} cx={cx[i]:.2f} cy={cy[i]:.2f} fh={fh[i]:.3f} ch={ch[i]:.2f}')
