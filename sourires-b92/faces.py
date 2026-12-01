# Find the main face in a clip segment: returns (cx, cy, face_h) as fractions of the (rotated) frame, or None.
import cv2, numpy as np, subprocess
DET=cv2.FaceDetectorYN.create('yunet.onnx','',(320,320),0.6,0.3,50)
def grab(path,t,rot,W=960):
    vf=([f'transpose={rot}'] if rot else [])+[f'scale={W}:-2','format=bgr24']
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',path,'-frames:v','1','-vf',','.join(vf),'-f','image2pipe','-vcodec','png','-'],capture_output=True)
    return cv2.imdecode(np.frombuffer(p.stdout,np.uint8),1)
def main_face(path,t,d,rot=0,n=5):
    pts=[]
    for k in range(n):
        im=grab(path,t+d*(k+.5)/n,rot)
        if im is None: continue
        h,w=im.shape[:2]; DET.setInputSize((w,h)); _,f=DET.detect(im)
        if f is None: continue
        # score: big faces near the centre win
        best=max(f,key=lambda r:r[3]*(1.2-abs((r[0]+r[2]/2)/w-.5)))
        pts.append(((best[0]+best[2]/2)/w,(best[1]+best[3]/2)/h,best[3]/h))
    if not pts: return None
    a=np.median(np.array(pts),0); return tuple(round(float(x),3) for x in a),len(pts)
if __name__=='__main__':
    import re,sys
    S=re.findall(r"\('([^']+)',([\d.]+),([\d.]+),([\d.]+),([\d.]+),([\d.]+),([\d.]+),(\d),'(\w+)'\)",open(sys.argv[1]).read())
    B=60/91.5
    for i,(f,t,b,sp,z,cx,cy,rot,g) in enumerate(S):
        d=float(b)*B*float(sp)
        print(i,f,'cur',cx,cy,z,'face',main_face('eff/'+f,float(t),max(d,0.3),int(rot)),flush=True)
