"""Create the Play graphics and a 16:9 H.264 trailer from project art and captures."""

import math
from pathlib import Path
import shutil
import subprocess
import sys
import wave

from PIL import Image, ImageDraw, ImageFont

from worlds import WORLDS, blend, dial

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "store"
WORK = ROOT / "build/marketing"
FONT_DIRECTORY = Path("C:/Windows/Fonts")
CREAM = "#eef5e6"
MUTED = "#aac0b2"
LIME = "#d6f68e"


def font(size, bold=False, body=False):
    path = "segoeuib.ttf" if body and bold else "segoeui.ttf" if body else "bahnschrift.ttf"
    face = ImageFont.truetype(str(FONT_DIRECTORY / path), size)
    if not body:
        face.set_variation_by_name("Bold" if bold else "Regular")
    return face


def text(draw, xy, value, size, *, color=CREAM, bold=False, anchor="lt", body=False):
    draw.text(xy, value, font=font(size,bold,body), anchor=anchor, fill=color)


def backdrop(w,h,spot=None):
    base = Image.new("RGB",(w,h))
    p = ImageDraw.Draw(base)
    step=max(8,w//38)
    sx,sy=spot or (w*.68,h*.46)
    for y in range(0,h,step):
        for x in range(0,w,step):
            distance=math.hypot((x-sx)/w,(y-sy)/h)
            strength=max(0,.56-distance*.8)
            tint=blend("#0f1618","#315947",strength + (0.032 if (x//step+y//step)%2 else 0))
            p.rectangle((x,y,x+step-1,y+step-1),fill=tint)
    return base


def world_face(index):
    return dial(Image.open(ROOT/"shared/res/drawable-nodpi"/f"world_{index+1:02}.png"))


def watch(canvas, image, cx, cy, size):
    d=ImageDraw.Draw(canvas)
    x,y=cx-size//2,cy-size//2
    accent="#899d94"
    d.rounded_rectangle((cx-size*.23,y-size*.27,cx+size*.23,y+size*1.26),
                        radius=round(size*.093),fill="#192527",outline="#385049",width=max(1,size//70))
    for k in range(4):
        yy=round(y+size*(1.08+k*.042))
        d.line((cx-size*.15,yy,cx+size*.15,yy),fill="#2c413c",width=max(1,size//100))
    d.rounded_rectangle((x+size*.91,y+size*.30,x+size*1.04,y+size*.48),
                        radius=max(3, size//32),fill="#50605b",outline="#142124",width=max(1, size//90))
    d.ellipse((x,y,x+size,y+size),fill="#222e30",outline="#0e1518",width=max(2,size//55))
    inset=max(3,size//32)
    d.ellipse((x+inset,y+inset,x+size-inset,y+size-inset),outline=accent,width=max(1,size//85))
    inset*=2
    dim=size-2*inset+1
    mask=Image.new("L",(dim,dim))
    ImageDraw.Draw(mask).ellipse((0,0,dim-1,dim-1),fill=255)
    canvas.paste(image.resize((dim,dim),Image.Resampling.LANCZOS),(x+inset,y+inset),mask)


def phone(canvas, capture, x, y, width):
    draw=ImageDraw.Draw(canvas)
    height=round(width*capture.height/capture.width)
    border=max(5,width//38)
    radius=max(10,width//14)
    draw.rounded_rectangle((x-2*border,y-border,x+width+2*border,y+height+2*border),
                           radius=radius+border,fill="#0b1112")
    draw.rounded_rectangle((x-border,y-border,x+width+border,y+height+border),
                           radius=radius+border,fill="#405650",outline="#83988c",width=max(2,width//300))
    mask=Image.new("L",(width,height))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,width-1,height-1),radius=radius,fill=255)
    canvas.paste(capture.resize((width,height),Image.Resampling.LANCZOS),(x,y),mask)


def feature():
    graphic = backdrop(1024,500)
    d=ImageDraw.Draw(graphic)
    d.rectangle((52,76,82,81),fill=LIME)
    text(d,(91,73),"C R A F T   W A T C H   F A C E",16,bold=True,color=LIME)
    text(d,(48,141),"Tiny worlds.",66,bold=True)
    text(d,(48,221),"On your wrist.",66,bold=True)
    text(d,(53,336),"20 original voxel scenes for Wear OS",23,body=True,color=MUTED)
    watch(graphic,world_face(13),891,227,214)
    watch(graphic,world_face(0),694,257,286)
    graphic.save(STORE/"feature-graphic.png",optimize=True)


def collection():
    canvas=backdrop(1600,1940)
    d=ImageDraw.Draw(canvas)
    text(d,(800,63),"CRAFT WATCH FACE",88,bold=True,anchor="mt")
    text(d,(800,169),"20 ORIGINAL VOXEL WORLDS",32,bold=True,color=LIME,anchor="mt")
    for index,world in enumerate(WORLDS):
        x=200+(index%4)*400
        y=360+(index//4)*333
        watch(canvas,world_face(index),x,y,202)
        d.rounded_rectangle((x-167,y+122,x+167,y+171),radius=15,fill="#14201e")
        text(d,(x,y+147),world[0],26,bold=True,anchor="mm")
    canvas.save(STORE/"all-20-worlds.jpg",quality=95,subsampling=0,optimize=True)


def phone_posters():
    for i,(title,caption) in enumerate([
        ("Explore 20 worlds","Browse original voxel scenes by theme."),
        ("Find your favorite","See how each scene looks on your watch."),
        ("Time at a glance","Preview the minimal always-on display."),
    ],1):
        raw = Image.open(ROOT/"build/captures/phone"/f"{i:02}.jpg")
        art=backdrop(1080,1920,(540,900))
        d=ImageDraw.Draw(art)
        d.rectangle((515,65,565,71),fill=LIME)
        text(d,(540,100),title,84,bold=True,anchor="mt")
        text(d,(540,212),caption,38,color=MUTED,anchor="mt",body=True)
        phone(art,raw,113,322,854)
        folder=STORE/"phone"
        folder.mkdir(exist_ok=True)
        art.save(folder/f"{i:02}.jpg",quality=95,subsampling=0,optimize=True)


def music(path, seconds):
    """Original four-chord arpeggio with a soft triangle/sine lead."""
    sample_rate=24000
    tempo=112
    beat=60/tempo
    scale=((48,55,60,63),(44,51,56,60),(51,58,63,67),(46,53,58,62))
    arr=bytearray()
    for i in range(round(seconds*sample_rate)):
        t=i/sample_rate
        step=int(t/(beat/2))
        notes=scale[(step//8)%len(scale)]
        note=notes[(0,2,1,3,0,1,3,2)[step%8]]+12
        at=t%(beat/2)
        hz=440*2**((note-69)/12)
        attack=min(1,at/.014)
        pluck=(math.sin(2*math.pi*hz*at)+.24*math.sin(4*math.pi*hz*at))*attack*math.exp(-at*9)
        bass=440*2**((notes[0]-69)/12)
        pulse=t%(beat*4)
        bed=math.sin(2*math.pi*bass*t)*min(1,pulse/.08)*math.exp(-pulse*1.15)
        gain=min(1,t/.5,max(0,(seconds-t)/1.4))
        arr.extend(round((pluck*.16+bed*.1)*gain*32767).to_bytes(2,"little",signed=True))
    with wave.open(str(path),"wb") as out:
        out.setparams((1,2,sample_rate,0,"NONE","not compressed"))
        out.writeframes(arr)


def trailer():
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    specs=[
        ("Craft Watch Face","Tiny voxel worlds for Wear OS",(0,13,19),4),
        ("One face. 20 worlds.","Pick a scene in the watch face editor.",tuple(range(20)),6),
        ("A world for every mood","From molten caves to snowy trails.",(2,3,18),5),
        ("Always-on display","A minimal clock for a quick glance.",(),5),
        ("Explore on your phone","Browse by theme and preview every world.",None,5),
        ("Craft Watch Face","For Wear OS 4 and later  ·  Galaxy Watch7", (8,11,19),5),
    ]
    clips=[]
    for i,(title,subtitle,indices,seconds) in enumerate(specs):
        scene=backdrop(1920,1080)
        d=ImageDraw.Draw(scene)
        if indices is not None and len(indices)==20:
            text(d,(960,97),title,103,bold=True,anchor="mt")
            text(d,(960,225),subtitle,42,anchor="mt",body=True,color=MUTED)
            for j,index in enumerate(indices):
                watch(scene,world_face(index),194+(j%10)*170,477+(j//10)*310,134)
        else:
            text(d,(108,211),"CRAFT WATCH FACE",30,bold=True,color=LIME)
            text(d,(102,281),title,87 if len(title)<20 else 73,bold=True)
            text(d,(108,405),subtitle,33,color=MUTED,body=True)
            if indices is None:
                raw=Image.open(ROOT/"build/captures/phone/02.jpg")
                phone(scene,raw,1268,115,480)
            elif not indices:
                shot=STORE/"wear-os/08-ambient.png"
                ambient=Image.open(shot)
                watch(scene,ambient,1440,536,535)
            else:
                watch(scene,world_face(indices[0]),1138,636,300)
                watch(scene,world_face(indices[1]),1666,609,303)
                watch(scene,world_face(indices[2]),1422,554,510)
        still=WORK/f"scene-{i:02}.jpg"
        scene.save(still,quality=95,subsampling=0)
        clip=WORK/f"scene-{i:02}.mp4"
        subprocess.run([ffmpeg,"-hide_banner","-loglevel","error","-y","-loop","1","-i",str(still),
                        "-vf",f"zoompan=z='min(1.035,1+on*0.00024)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,format=yuv420p,fade=t=in:d=0.24,fade=t=out:st={seconds-.25}:d=0.25",
                        "-t",str(seconds),"-an","-c:v","libx264","-threads","3","-preset","fast","-crf","19",str(clip)],check=True)
        clips.append(clip)
    join=WORK/"scenes.txt"
    join.write_text("".join(f"file '{p.name}'\n" for p in clips),encoding="utf-8")
    track=WORK/"track.wav"
    music(track,sum(row[3] for row in specs))
    subprocess.run([ffmpeg,"-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(join),
                    "-i",str(track),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","128k",
                    "-shortest","-movflags","+faststart",str(STORE/"craft-watch-face-trailer.mp4")],check=True)


if __name__=="__main__":
    STORE.mkdir(exist_ok=True)
    WORK.mkdir(parents=True,exist_ok=True)
    if "--graphics" in sys.argv or len(sys.argv)==1:
        feature()
        collection()
        with Image.open(ROOT/"shared/res/drawable-nodpi/app_icon.png") as icon:
            icon.convert("RGBA").save(STORE/"app-icon.png",optimize=True)
    if "--phone" in sys.argv or len(sys.argv)==1:
        phone_posters()
    if "--video" in sys.argv or len(sys.argv)==1:
        trailer()
