import sys; sys.path.insert(0,'.')
from prep import fam
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math, os
W,H=1600,900
G="/usr/share/fonts/truetype/google-fonts/"; D="/usr/share/fonts/truetype/dejavu/"
def lora(sz,wt=600,it=False):
    f=ImageFont.truetype(G+("Lora-Italic-Variable.ttf" if it else "Lora-Variable.ttf"),sz)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
M=lambda s:ImageFont.truetype(D+"DejaVuSansMono.ttf",s); MB=lambda s:ImageFont.truetype(D+"DejaVuSansMono-Bold.ttf",s)
HAND=lambda s:ImageFont.truetype("Caveat-700.ttf",s)
PAPER=(245,241,232); INK=(36,33,29); SOFT=(122,114,102); NAVY=(31,78,140); ORANGE=(224,102,42); COPPER=(184,112,62)
rng=np.random.default_rng(4)
FAMS=["Nylon","Phenolic","Polyurethane","Silicone","Epoxy","PTFE / fluoropolymer"]
SHORT={"PTFE / fluoropolymer":"PTFE"}
rows=[fam.set_index("family").loc[f] for f in FAMS]
XS=np.linspace(260,1340,6)
COLL_Y=372; BAR_Y=600; CUP_TOP=540
base=Image.new("RGB",(W,H),PAPER); a=np.array(base,np.int16)+rng.normal(0,2.0,(H,W,1)).astype(np.int16)
BASE=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def static(d):
    d.text((80,64),"ASTM E595  ·  125 °C  ·  24 h  ·  VACUUM",font=M(17),fill=SOFT)
    d.text((76,100),"12,852 vacuum tests.",font=lora(62),fill=INK)
    d.text((76,172),"Fewer than half pass.",font=lora(62),fill=ORANGE)
    # collector plate
    d.rounded_rectangle([170,COLL_Y-14,1430,COLL_Y+8],radius=4,fill=(200,204,208),outline=(150,154,160),width=2)
    d.text((1430,COLL_Y-44),"collector plate · 25 °C",font=M(15),fill=SOFT,anchor="ra")
    # heater bar
    d.rounded_rectangle([150,BAR_Y,1450,BAR_Y+46],radius=8,fill=COPPER,outline=(140,82,44),width=2)
    for x in range(170,1440,26): d.line([(x,BAR_Y+8),(x+12,BAR_Y+38)],fill=(160,96,52),width=2)
    d.text((1430,BAR_Y+23),"HEATER BAR · 125 °C",font=MB(15),fill=(250,232,214),anchor="rm")
    d.text((80,H-46),"Family medians from NASA Goddard's outgassing database. Illustration, not to scale.",font=M(14),fill=SOFT)
    d.text((W-80,H-46),"fail if TML > 1.0 % or CVCM > 0.10 %",font=M(14),fill=SOFT,anchor="ra")
def cup(d,x):
    d.polygon([(x-58,CUP_TOP),(x+58,CUP_TOP),(x+46,BAR_Y),(x-46,BAR_Y)],fill=(228,222,210),outline=INK)
    d.rectangle([x-40,CUP_TOP+14,x+40,BAR_Y-6],fill=(210,196,170))
    # exit port / chimney
    d.rectangle([x-12,CUP_TOP-22,x+12,CUP_TOP],outline=INK,fill=PAPER,width=2)
def frame(t,stamps):  # t in [0,1] of 24h, stamps = how many stamps shown
    im=BASE.copy(); d=ImageDraw.Draw(im,"RGBA"); static(d)
    hrs=int(round(t*24))
    d.text((W-80,100),f"{hrs:>2d} h",font=MB(64),fill=INK,anchor="ra")
    d.text((W-80,178),"of 24",font=M(18),fill=SOFT,anchor="ra")
    for i,(x,r) in enumerate(zip(XS,rows)):
        tml,cv=r.med_tml,r.med_cvcm
        # deposit
        lvl=np.clip(math.log10(max(cv,0.005)/0.005)/math.log10(0.2/0.005),0,1)*t
        w=40+70*lvl
        if lvl>0: d.ellipse([x-w,COLL_Y+8,x+w,COLL_Y+22],fill=(110,80,40,int(40+190*lvl)))
        # vapor dots
        nd=int(4+14*min(tml/2.0,1))
        if 0<t<1:
            for k in range(nd):
                ph=(k/nd+t*3.0)%1.0
                yy=CUP_TOP-24-(CUP_TOP-24-COLL_Y-26)*ph
                xx=x+math.sin(k*1.7+ph*6)*10*(1-ph)
                d.ellipse([xx-3,yy-3,xx+3,yy+3],fill=(120,110,98,int(200*(1-ph*0.6))))
        cup(d,x)
        name=SHORT.get(FAMS[i],FAMS[i])
        d.text((x,BAR_Y+78),name,font=lora(26,600),fill=INK,anchor="mm")
        d.text((x,BAR_Y+110),f"TML {tml*t:.2f} %",font=M(16),fill=NAVY if tml*t>1 else INK,anchor="mm")
        d.text((x,BAR_Y+134),f"CVCM {cv*t:.2f} %",font=M(16),fill=ORANGE if cv*t>0.1 else INK,anchor="mm")
        if i<stamps:
            fail_t,fail_c=tml>1.0,cv>0.10
            ok=not(fail_t or fail_c)
            label="PASS" if ok else "FAIL"
            why="" if ok else ("mass loss" if fail_t else "condensables")
            col=(70,110,80) if ok else ORANGE
            s=Image.new("RGBA",(170,64),(0,0,0,0)); sd=ImageDraw.Draw(s)
            sd.rounded_rectangle([3,3,166,60],radius=8,outline=col+(230,),width=4)
            sd.text((85,32),label,font=MB(30),fill=col+(230,),anchor="mm")
            s=s.rotate(-7 if i%2 else 6,expand=True,resample=Image.BICUBIC)
            im.paste(s,(int(x-s.width/2),int(CUP_TOP-150)),s)
            if why: d.text((x,CUP_TOP-60),why,font=HAND(26),fill=col,anchor="mm")
    return im
final=frame(1.0,6)
frames=[final]; durs=[2600]
for t in np.linspace(0,1,17):
    frames.append(frame(t,0)); durs.append(110)
durs[-1]=500
for s in range(1,7):
    frames.append(frame(1.0,s)); durs.append(320)
frames.append(final); durs.append(3200)
frames=[f.resize((1400,788),Image.LANCZOS) for f in frames]
pal=frames[0].quantize(colors=128,method=Image.Quantize.MEDIANCUT)
q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
q[0].save("outgassing-cover.gif",save_all=True,append_images=q[1:],duration=durs,loop=0,optimize=True)
frames[0].save("outgassing-cover-still.png"); frames[10].save("covmid.png")
print(os.path.getsize("outgassing-cover.gif")//1024,"KB",len(frames))
