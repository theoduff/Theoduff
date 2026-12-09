# Trend 2: top-down drone on a skiff, the boat is the "I" of "LIFE"; virtual drone rise (zoom-out) with the word locked to the boat.
import numpy as np, subprocess, cv2, math
from PIL import Image, ImageDraw, ImageFont
SRC='eff/DJI_0036.mp4'; T0=2.0; DUR=9.4; FPS=30; W,H=1080,1920
SW,SH=3840,2160; PAD=400                         # reflect-pad water above/below so the "drone" can rise past the frame
CX,CY=0.489*SW, 0.49*SH+PAD; HULL=0.54*SH        # skiff centre and length in padded source pixels
HULL_TOP=CY-HULL/2
H_START,H_END=1650,SH+2*PAD-10                    # crop height: start close, end high above
FONT=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf',400)
def word_layer():
    # "L" and "FE" with a gap where the boat sits, rendered once at high res
    d=ImageDraw.Draw(Image.new('L',(10,10)))
    wl=d.textlength('L',font=FONT); wfe=d.textlength('FE',font=FONT); gap=1.15*wl
    asc,desc=FONT.getmetrics(); img=Image.new('L',(int(wl+gap+wfe)+60,asc+desc+40),0)
    dd=ImageDraw.Draw(img); dd.text((20,10),'L',font=FONT,fill=255); dd.text((20+wl+gap,10),'FE',font=FONT,fill=255)
    bb=img.getbbox(); img=img.crop(bb)
    gap_centre=(20+wl+gap/2)-bb[0]
    return img,gap_centre
WORD,GAPC=word_layer(); WH=WORD.height
_m=np.asarray(WORD)>128; _row=_m[WH//2]; _ink=np.nonzero(_row)[0]
_runs=np.split(_ink,np.nonzero(np.diff(_ink)>1)[0]+1)      # ink runs on the middle row: L | F | E...
GAPC=(_runs[0][-1]+_runs[1][0])/2; print('gap centre',GAPC,'gap px',_runs[1][0]-_runs[0][-1])
CAP_WORLD=0.17*HULL                               # cap height in source pixels (locked to the boat)
TEXT_Y_WORLD=HULL_TOP+0.33*HULL                   # text sits on the bow half, clear of the rower
BX=np.load('trend2_boatx.npy'); KS=7
BX=np.convolve(np.pad(BX,KS,mode='edge'),np.ones(2*KS+1)/(2*KS+1),'same')[KS:-KS]
def ease(x): return 1-(1-x)**2.2
def grade(rgb):
    return rgb   # untouched: the rush's own natural colours
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',str(T0),'-i',SRC,'-t',str(DUR),'-vf',f'fps={FPS},format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p',
    '-c:a','aac','-movflags','+faststart','trend2_life_b92.mp4'],stdin=subprocess.PIPE)
n=round(DUR*FPS)
for k in range(n):
    buf=dec.stdout.read(SW*SH*3)
    if len(buf)<SW*SH*3: break
    fr=np.frombuffer(buf,np.uint8).reshape(SH,SW,3)
    fr=cv2.copyMakeBorder(fr,PAD,PAD,0,0,cv2.BORDER_REFLECT)
    p=ease(k/(n-1)); ch=H_START+(H_END-H_START)*p; cw=ch*9/16
    bx=BX[min(k,len(BX)-1)]; x0=bx-cw/2; y0=CY-ch/2
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]])
    out=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_AREA if ch>H else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    out=grade(out)
    # text locked to world coordinates
    s=H/ch; cap=CAP_WORLD*s; scale=cap/(WH*0.92)
    tw,th=max(1,int(WORD.width*scale)),max(1,int(WH*scale))
    m=WORD.resize((tw,th),Image.LANCZOS)
    tx=int(round((bx-x0)*s-GAPC*scale)); ty=int((TEXT_Y_WORLD-y0)*s-th/2)
    img=Image.fromarray(out)
    img.paste((255,255,255),(tx,ty),m)
    enc.stdin.write(np.asarray(img).tobytes())
enc.stdin.close(); enc.wait(); dec.kill(); print('frames',k+1)
