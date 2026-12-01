# "Bourrin" effort reel for Boulogne 92, cut on the beat of the user's track (91.5 BPM, drop at 15.81 s).
import subprocess, os, math
from stats import stats
from faces import main_face
TM,TS=0.40,0.32  # target mean luma and saturation for every shot
B=60/91.5; M0=10.56; FPS=30; os.makedirs('bclips',exist_ok=True)
E='eff/'
# (file, src_t, beats, speed, zoom, cx, cy, rot, grade)
S=[
 # (file, src_t, beats, speed, zoom, cx, cy, rot, grade, auto_face)
 ('C4702_0.mov',0.5,2,.5,1.0,.5,.5,0,'slog',0),
 ('C4569_0.mp4',2.8,2,.5,1.6,.5,.4,0,'slog',1),
 ('FX3020260305_9593_15.mp4',4.0,2,.5,1.3,.5,.45,0,'slog',1),
 ('C4574_0.mov',1.0,2,1,1.2,.5,.45,0,'slog',1),
 # DROP
 ('C5060_1.mp4',8.4,1,1,1.0,.5,.5,0,'rec',1),
 ('C4660_5.mov',4.5,1,1,1.5,.5,.42,0,'slog',1),
 ('C5026_10.mp4',4.2,1,1,1.0,.5,.5,0,'rec',1),
 ('C4722_8.mp4',1.0,1,1,1.3,.5,.5,2,'slog',1),
 ('C4995_1.mp4',2.0,1,1,1.0,.5,.5,0,'rec',1),
 ('C4728_80.mov',2.0,1,1,1.6,.5,.55,0,'slog',1),
 ('C5025_3.mp4',4.8,1,1,1.0,.5,.5,0,'rec',1),
 ('C4693_10.mp4',8.5,1,1,1.1,.5,.5,2,'slog',1),
 # half-beat rush
 ('C5028_20.mp4',4.5,.5,1,1.0,.5,.5,0,'rec',1),
 ('C4561_0.mov',1.0,.5,1,1.6,.5,.35,0,'slog',1),
 ('C5067_13.mp4',5.0,.5,1,1.0,.5,.45,0,'rec',0),
 ('C4636_20.mov',2.0,.5,1,1.3,.4,.55,0,'slog',1),
 ('C4852_13.mp4',5.0,.5,1,1.0,.5,.5,0,'slog',1),
 ('C4601_2.mp4',0.5,.5,1,1.5,.5,.5,0,'slog',1),
 ('C4668_6.mp4',3.0,1,1,1.5,.5,.5,0,'slog',1),
 # break: slow-mo face
 ('C4608_12.mp4',6.0,2,.4,1.7,.5,.4,0,'slog',1),
 # relaunch
 ('C5065_34.mp4',5.0,2,1,1.0,.5,.5,0,'rec',1),
 ('C4597_4.mp4',3.0,2,1,1.3,.5,.5,0,'slog',1),
 ('C5069_14.mp4',4.5,2,1,1.0,.5,.5,0,'rec',1),
 ('C4714_32.mov',3.5,2,1,1.2,.5,.55,0,'slog',1),
 # exhausted ending
 ('C4674_24.mov',0.5,3,1,1.4,.5,.4,0,'slog',1),
 ('C4654_0.mov',1.5,3,1,1.3,.45,.22,0,'slog',0),
]
cum=0; files=[]
for i,(f,t,beats,sp,z,cx,cy,rot,g,auto) in enumerate(S):
    f0=round(cum*B*FPS); cum+=beats; f1=round(cum*B*FPS); nf=f1-f0
    src_d=nf/FPS+0.4
    o=f'bclips/s{i:02d}.mp4'; REDO=os.environ.get('REDO')
    if REDO is not None and str(i) not in REDO.split(',') and os.path.exists(o): files.append(o); continue
    if auto:
        r=main_face(E+f,t,max(nf/FPS*sp,0.3),rot)
        if r and r[0][2]>=0.04 and 0.08<r[0][1]<0.85:
            fx,fy,fh=r[0]; cx=fx; cy=fy+0.10/z
            print(f'   shot {i} face at ({fx:.2f},{fy:.2f}) h={fh:.2f} -> centre ({cx:.2f},{cy:.2f})',flush=True)
        else: print(f'   shot {i} no reliable face, manual centre',flush=True)
    vf=[]
    if rot: vf.append(f'transpose={rot}')
    vf.append(f"crop=w='min(iw,ih*9/16)/{z}':h='min(iw,ih*9/16)/{z}*16/9':x='max(0,min(iw-ow,{cx}*iw-ow/2))':y='max(0,min(ih-oh,{cy}*ih-oh/2))'")
    vf.append('scale=1080:1920:flags=lanczos')
    if g=='slog': vf+=['format=yuv444p10le','lut3d=slog3doux.cube','eq=contrast=1.12:saturation=1.05:gamma=0.95']
    else: vf+=['eq=contrast=1.18:saturation=1.08:gamma=0.93']
    # --- harmonise: measure this shot after the base grade, then levels + gamma + saturation to common targets
    probe=f'bclips/p{i:02d}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',E+f,'-t',f'{nf/FPS*sp+0.1:.3f}','-an','-vf',','.join(vf)+',scale=216:384','-c:v','libx264','-crf','12',probe])
    m,lo,hi,sa=stats(probe)
    lo=min(lo,0.08); hi=max(hi,0.55)
    ma=min(max((m-lo)/(hi-lo),0.05),0.95)
    gam=min(max(math.log(ma)/math.log(TM),0.55),2.2)
    sat=min(max(TS/max(sa,0.05),0.7),1.45)
    vf.append(f'colorlevels=rimin={lo:.3f}:gimin={lo:.3f}:bimin={lo:.3f}:rimax={hi:.3f}:gimax={hi:.3f}:bimax={hi:.3f}')
    vf.append(f'eq=gamma={gam:.3f}:saturation={sat:.3f}')
    print(f'   shot {i} m={m:.2f} lo={lo:.2f} hi={hi:.2f} sat={sa:.2f} -> gamma={gam:.2f} satx={sat:.2f}',flush=True)
    vf.append(f'setpts=(PTS-STARTPTS)/{sp}')
    vf.append(f'fps={FPS}')
    vf.append("zoompan=z='1+0.07*exp(-on/3)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30")
    vf.append('vignette=PI/7')
    if i==4: vf.append('fade=t=in:st=0:d=0.17:color=white')
    vf.append(f'trim=end_frame={nf},format=yuv420p')
    o=f'bclips/s{i:02d}.mp4'; files.append(o)
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',E+f,'-t',f'{src_d:.3f}','-an','-vf',','.join(vf),'-c:v','libx264','-preset','medium','-crf','16','-r','30',o],capture_output=True,text=True)
    n=subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip()
    print(i,f,nf,n,r.stderr[-150:],flush=True)
total=cum*B
open('bclips/list.txt','w').write(''.join(f"file 's{i:02d}.mp4'\n" for i in range(len(S))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','bclips/list.txt','-ss',str(M0),'-t',f'{total:.3f}','-i','music_user.mp3',
  '-map','0:v','-map','1:a','-c:v','copy','-af',f'afade=t=out:st={total-0.45:.3f}:d=0.45','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','bourrin_b92_v3.mp4'],check=True)
print('total',total)
