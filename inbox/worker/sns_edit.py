#!/usr/bin/env python3
"""사진·영상 -> 채널별 파일.  사용: python3 sns_edit.py plan.json out/
plan.json:
{"title":"표지 문구","hook":"첫 화면 문구",
 "clips":[{"file":"a.mp4","start":0,"end":4.5,"text":"자막"},{"file":"b.jpg","sec":2.5,"text":"자막"}],
 "photos":["b.jpg","c.jpg"], "gifs":[{"file":"a.mp4","start":1,"end":4}], "bgm":null}
"format":"long" 이면 가로 1920x1080 롱폼(롱폼.mp4), 없으면 세로 1080x1920(세로영상.mp4).
클립에 "subs":[{"start":0.4,"end":2.1,"text":"말 자막"}] 을 주면 그 클립 시작 기준 시간에 자막이 바뀜.
클립에 "chapter":"소제목" 을 주면 롱폼 챕터 시간표(챕터.txt)를 만듦.
자막 줄바꿈은 \\n 으로 직접 지정. 지정하지 않으면 단어 단위로 균형 있게 나눔.
"""
import json,sys,subprocess,os,tempfile
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
W,H,FPS=1080,1920,30
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(s):
    for i in range(10):
        f=ImageFont.truetype(FONT,s,index=i)
        if "KR" in f.getname()[0]: return f
    return ImageFont.truetype(FONT,s)
def run(c):
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: sys.exit("실패: "+" ".join(c)[:300]+"\n"+r.stderr[-1500:])
    return r.stdout
def probe(p):
    d=json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",p]))
    return float(d["format"].get("duration",0)),any(s["codec_type"]=="audio" for s in d["streams"])
def wrap(t,f,maxw):
    if "\n" in t: return t.split("\n")
    w=t.split()
    if f.getlength(t)<=maxw: return [t]
    for n in (2,3,4):           # 줄 길이 차이가 가장 작은 단어 경계
        best=None
        def rec(i,k,ls):
            nonlocal best
            if k==1:
                c=ls+[" ".join(w[i:])]
                m=[f.getlength(x) for x in c]
                if max(m)<=maxw and (best is None or max(m)-min(m)<best[0]): best=(max(m)-min(m),c)
                return
            for j in range(i+1,len(w)-k+2): rec(j,k-1,ls+[" ".join(w[i:j])])
        if len(w)>=n: rec(0,n,[])
        if best: return best[1]
    sys.exit("자막이 너무 깁니다: "+t)
def caption(t,p,size,y):  # 가로는 max폭과 글자 크기를 줄임
    if W>H: size=int(size*.86)
    draw_caption(t,p,size,y)
def draw_caption(t,p,size,y):       # y: 글상자 중심. 아래 약 20%는 앱 버튼 자리라 피함
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im); f=font(size)
    ls=wrap(t,f,W-220); lh=int(size*1.36); y0=y-lh*len(ls)//2
    for i,l in enumerate(ls):
        d.text((W//2,y0+lh*i+lh//2),l,font=f,anchor="mm",fill="white",stroke_width=max(4,size//11),stroke_fill=(0,0,0,235))
    im.save(p)
def load(p):
    try:
        import pillow_heif; pillow_heif.register_heif_opener()
    except ImportError: pass
    return ImageOps.exif_transpose(Image.open(p)).convert("RGB")
def frame(im,w,h):             # 자르지 않고 흐린 배경 위에 전체를 담음, 비율이 비슷하면 꽉 채움
    r=(im.width/im.height)/(w/h)
    if .8<r<1.25: return ImageOps.fit(im,(w,h),Image.LANCZOS)
    bg=ImageOps.fit(im,(w,h)).filter(ImageFilter.GaussianBlur(40)).point(lambda v:int(v*.6))
    fg=ImageOps.contain(im,(w,h),Image.LANCZOS); bg.paste(fg,((w-fg.width)//2,(h-fg.height)//2)); return bg
def main(planp,out):
    global W,H
    P=json.load(open(planp,encoding="utf-8")); base=os.path.dirname(os.path.abspath(planp)); os.makedirs(out,exist_ok=True)
    long=P.get("format")=="long"
    if long: W,H=1920,1080
    hy,cy=(H//2,H-130) if long else (620,1330); name="롱폼" if long else "세로영상"; ch=[]
    A=lambda f:f if os.path.isabs(f) else os.path.join(base,f)
    for i,p in enumerate(P.get("photos",[]),1):
        im=load(A(p)); frame(im,1080,1350).save(f"{out}/인스타_{i:02d}.jpg",quality=93)
        b=im.copy(); b.thumbnail((1600,1600),Image.LANCZOS); b.save(f"{out}/블로그_{i:02d}.jpg",quality=90)
    for i,g in enumerate(P.get("gifs",[]),1):   # 블로그용 움직이는 사진: 2~4초, 8MB 이하
        for w,f in ((540,12),(420,10),(320,8)):
            o=f"{out}/블로그_GIF_{i:02d}.gif"; run(["ffmpeg","-y","-v","error","-ss",str(g["start"]),"-t",str(min(4,g["end"]-g["start"])),"-i",A(g["file"]),"-vf",f"fps={f},scale={w}:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer","-loop","0",o])
            if os.path.getsize(o)<8e6: break
    if not P.get("clips"): return
    with tempfile.TemporaryDirectory() as T:
        segs=[];tot=0
        for i,c in enumerate(P["clips"]):
            if c.get("chapter"): ch.append((tot,c["chapter"]))
            src=A(c["file"]); seg=f"{T}/{i}.mp4"; ov=f"{T}/{i}.png"
            Image.new("RGBA",(W,H)).save(ov)
            if i==0 and P.get("hook"): caption(P["hook"],ov,92,hy)
            elif c.get("text"): caption(c["text"],ov,66,cy)
            if src.lower().endswith((".jpg",".jpeg",".png",".heic",".webp")):
                dur=float(c.get("sec",2.5)); im=f"{T}/{i}.jpg"; frame(load(src),W*2,H*2).save(im,quality=95); n=int(dur*FPS)
                ins=["-i",im,"-i",ov,"-f","lavfi","-t",str(dur),"-i","anullsrc=r=48000:cl=stereo"]; au="2:a"
                v=f"[0:v]zoompan=z='1+0.06*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS}[b]"
            else:
                full,has=probe(src); s=float(c.get("start",0)); dur=min(float(c.get("end",full)),full)-s
                if dur<=0: sys.exit("구간 오류: "+c["file"])
                ins=["-ss",str(s),"-t",str(dur),"-i",src,"-i",ov,"-f","lavfi","-t",str(dur),"-i","anullsrc=r=48000:cl=stereo"]; au="0:a" if has else "2:a"
                v=(f"[0:v]split[x][y];[x]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.15[g];"
                   f"[y]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2[f];[g][f]overlay=(W-w)/2:(H-h)/2,fps={FPS}[b]")
            chain="[b][1:v]overlay=0:0[o0]"; last="o0"
            for j,sb in enumerate(c.get("subs",[])):
                sp=f"{T}/{i}_{j}.png"; caption(sb["text"],sp,66,cy); ins+=["-i",sp]
                chain+=f";[{last}][{3+j}:v]overlay=0:0:enable='between(t,{sb['start']},{sb['end']})'[o{j+1}]"; last=f"o{j+1}"
            run(["ffmpeg","-y","-v","error",*ins,"-filter_complex",
                 f"{v};{chain};[{last}]setsar=1,format=yuv420p[v];[{au}]aresample=48000,aformat=channel_layouts=stereo,apad[a]",
                 "-map","[v]","-map","[a]","-t",f"{dur:.3f}","-r",str(FPS),"-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k",seg])
            segs.append(seg);tot+=dur
        open(f"{T}/l","w").write("".join(f"file '{s}'\n" for s in segs))
        if tot>180 and not long: print("주의: 3분을 넘으면 쇼츠로 분류되지 않습니다")
        cmd=["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{T}/l"]
        af="[0:a]loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
        if P.get("bgm"): cmd+=["-stream_loop","-1","-i",A(P["bgm"])]; af="[1:a]volume=0.18[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
        run(cmd+["-filter_complex",af,"-map","0:v","-map","[a]","-t",f"{tot:.3f}","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{out}/{name}.mp4"])
        run(["ffmpeg","-y","-v","error","-ss","0.5","-i",f"{out}/{name}.mp4","-frames:v","1","-q:v","2",f"{out}/{name}_표지.jpg"])
    if long and ch:
        ch[0]=(0,ch[0][1]); open(f"{out}/챕터.txt","w",encoding="utf-8").write("\n".join(f"{int(t)//60:02d}:{int(t)%60:02d} {x}" for t,x in ch))
    print("완성",round(tot,1),"초")
if __name__=="__main__": main(*sys.argv[1:3])
