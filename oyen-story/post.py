"""Captions, vignette, crossfades, encode. usage: post.py FRAMEDIR audio.wav out.mp4"""
import sys, subprocess, tempfile, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, A, O = sys.argv[1:]; W, H, FPS = 1080, 1920, 12
CUTS=[0,8,15,24,32,40,46,52,60]
CAP=[(1.0,3.6,'Oyen Masih Menunggu','title'),(4.2,7.6,'Setiap petang,\nAtuk dan Oyen duduk di sini.'),(8.4,11.4,'Tak banyak yang Atuk ada.'),(11.7,14.7,'Tapi Oyen tak pernah\nrasa kurang.'),
 (15.6,19.2,'Suatu pagi,\nAtuk pergi ke hospital.'),(19.7,23.6,'"Tunggu Atuk ya, Oyen."'),(24.6,27.6,'Oyen tunggu. Sehari.'),(28.1,31.6,'Seminggu.'),(32.6,35.8,'Hujan pun,\ndia tunggu.'),(36.4,39.6,'Mana tahu,\nmalam ini Atuk balik.'),
 (40.6,45.6,'Selipar Atuk\nmasih di situ.'),(46.7,51.5,'Tapi Atuk\ntak pernah pulang.'),(54.0,59.3,'Sayangi mereka,\nselagi masih ada.')]
def font(s, bold=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf'%('-Bold' if bold else ''),'/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf'%('Bold' if bold else 'Regular')):
        try: return ImageFont.truetype(p, s)
        except OSError: pass
    raise SystemExit('no font')
def layer(txt, title):
    s = 84 if title else 58; f = font(s)
    while max(f.getlength(l) for l in txt.split('\n')) > 900: s -= 2; f = font(s)
    y = 660 if title else 1590 if 'selagi' in txt else 1400   # clear of Reels/TikTok buttons and caption area
    sh = Image.new('L',(W,H)); ImageDraw.Draw(sh).multiline_text((W/2,y+4),txt,font=f,fill=255,anchor='mm',align='center',spacing=18,stroke_width=7); sh = sh.filter(ImageFilter.GaussianBlur(9))
    tx = Image.new('L',(W,H)); ImageDraw.Draw(tx).multiline_text((W/2,y),txt,font=f,fill=255,anchor='mm',align='center',spacing=18)
    return np.asarray(sh,np.float32)[...,None]/255*.85, np.asarray(tx,np.float32)[...,None]/255
caps=[(a,b,*layer(x[0],len(x)>1)) for a,b,*x in CAP]
yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j]; vig=1.12*(1-.24*np.clip((xx**2*.6+yy**2*.8),0,1.4)**1.5)[...,None].astype(np.float32)
def load(f): return np.asarray(Image.open(f'{D}/{f:04d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,55,2)),np.float32)
X=['-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709']
def segment(job):                      # one scene range per process, joined losslessly afterwards
    a0,b0,out=job
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-r','24',*X,'-threads','2',out],stdin=subprocess.PIPE)
    for f in range(a0,b0):
        t=f/FPS; im=load(f)*vig
        for c in CUTS[1:-1]:           # dip to black between scenes
            if abs(t-c)<.42: im=im*min(1,(abs(t+.5/FPS-c))/.42)
        im=im*min(1,t/1.0)*min(1,max(0,(59.8-t)/1.3))
        for a,b,sh,tx in caps:
            if a<=t<b: k=min(1,(t-a)/.5,(b-t)/.5); im=im*(1-sh*k); im=im*(1-tx*k)+np.array([255,244,226],np.float32)*tx*k
        p.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(out)
    return out
if __name__=='__main__':
    E=[0,180,384,552,720]
    with tempfile.TemporaryDirectory() as d:
        with Pool(4) as pool: segs=pool.map(segment,[(E[i],E[i+1],f'{d}/{i}.mp4') for i in range(4)],1)
        open(f'{d}/l','w').write(''.join(f"file '{x}'\n" for x in segs))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{d}/l','-i',A,'-c:v','copy','-c:a','aac','-b:a','192k','-t','60','-movflags','+faststart',O],check=True)
