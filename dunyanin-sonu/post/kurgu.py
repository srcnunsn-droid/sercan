"""Kareleri birlestirir: olcek, bloom, renk, gren, gecisler, baslik, ses. python kurgu.py RENDER_DIR cikti.mp4"""
import subprocess, sys, os, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
R,OUT=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); TMP=os.path.join(R,'tmp'); os.makedirs(TMP,exist_ok=True)
D={1:132,2:138,3:144,4:132,5:156,6:192}
# baslik
im=Image.new('RGBA',(1920,804),(0,0,0,0)); dr=ImageDraw.Draw(im); FT='/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
def spaced(txt,y,size,w,track,col):
    f=ImageFont.truetype(FT%w,size); W=sum(f.getlength(ch)+track for ch in txt)-track; x=960-W/2
    for ch in txt: dr.text((x,y),ch,font=f,fill=col,anchor='ls'); x+=f.getlength(ch)+track
spaced('DÜNYANIN SONU',436,104,'Light',30,(245,238,230,255)); im.save(os.path.join(TMP,'title.png'))
FX={1:'fade=in:0:20',2:'fade=in:0:8,fade=out:132:6:color=white',3:'fade=in:0:9:color=white,fade=out:139:5',4:'fade=in:0:7,fade=out:123:6',5:'fade=in:0:10,fade=out:142:14',6:'fade=in:0:22'}
def seg(k):
    d=os.path.join(R,f's{k}'); have=sorted(int(f[:4]) for f in os.listdir(d) if f[4:]=='.png'); full=len(have)>=D[k]; o=os.path.join(TMP,f's{k}.mp4')
    if full: inp=['-framerate','24','-i',f'{d}/%04d.png']; pre=''
    else:    # yalniz cift kareler: hareket telafili ara kare
        ev=[f for f in have if f%2==0]; assert len(ev)==D[k]//2,(k,len(ev))
        l=os.path.join(TMP,f'l{k}.txt'); open(l,'w').write(''.join(f"file '{d}/{f:04d}.png'\nduration 0.0833333\n" for f in ev+[ev[-1]])); inp=['-r','12','-f','concat','-safe','0','-i',l]
        pre='format=yuv444p,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=2,'
    g=(f'[0:v]{pre}scale=1920:804:flags=lanczos,format=gbrp,split[a][b];'
       "[b]scale=480:201,curves=all='0/0 0.55/0 0.85/0.55 1/1',gblur=sigma=9,scale=1920:804:flags=bicubic,format=gbrp[bl];"
       "[a]unsharp=5:5:0.45,format=gbrp[a2];[a2][bl]blend=all_mode=screen:all_opacity=0.42,format=gbrp,vignette=PI/5.2,"
       "colorbalance=rs=-.015:bs=.02:rh=.02:bh=-.015,noise=alls=5:allf=t[v];")
    ex=[]
    if k==6: ex=['-loop','1','-framerate','24','-i',os.path.join(TMP,'title.png')]; g+='[1:v]format=rgba,fade=in:st=4.5:d=1.4:alpha=1[ti];[v][ti]overlay=shortest=1:format=gbrp,'+FX[k]+',fade=out:170:20[w];'
    else: g+=f'[v]{FX[k]}[w];'
    g+='[w]pad=1920:1080:0:138:black,format=yuv420p[o]'
    subprocess.run(['ffmpeg','-v','error','-y',*inp,*ex,'-filter_complex',g,'-map','[o]','-frames:v',str(D[k]),'-r','24','-c:v','libx264','-crf','12','-preset','veryfast',o],check=True); print('plan',k,'tam' if full else 'ara kareli'); return o
ks=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else list(D)
with cf.ThreadPoolExecutor(2) as ex: segs=list(ex.map(seg,ks))
wav=os.path.join(TMP,'ses.wav')
if ks==list(D): subprocess.run([sys.executable,os.path.join(HERE,'ses.py'),wav],check=True)
l=os.path.join(TMP,'all.txt'); open(l,'w').write(''.join(f"file '{s}'\n" for s in segs))
snd=['-i',wav,'-c:a','aac','-b:a','256k'] if ks==list(D) else []
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,*snd,'-c:v','libx264','-crf','23','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',OUT],check=True)
