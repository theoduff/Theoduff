import subprocess, numpy as np, sys, glob
def stats(p, vf=''):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',(vf+',' if vf else '')+'select=not(mod(n\\,4)),scale=108:192,format=rgb24','-vsync','0','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,192,108,3).astype(float)/255
    Y=a@[.2126,.7152,.0722]; mx=a.max(3); mn=a.min(3); sat=((mx-mn)/(mx+1e-6))[Y>0.06].mean()
    return Y.mean(),np.percentile(Y,2),np.percentile(Y,98),sat
if __name__=='__main__':
    for p in sorted(glob.glob(sys.argv[1])):
        m,lo,hi,s=stats(p); print(f"{p} mean={m:.2f} p2={lo:.2f} p98={hi:.2f} sat={s:.2f}")
