import sys; sys.path.insert(0,'.')
from prep import *
import matplotlib, matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, FancyArrowPatch
for f in ["Caveat-700.ttf","/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf","/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"]:
    fm.fontManager.addfont(f)
PAPER="#f5f1e8"; INK="#24211d"; SOFT="#7a7266"; NAVY="#1f4e8c"; ORANGE="#e0662a"; BOX="#e6dcc6"
HAND=dict(family="Caveat",fontsize=17)
plt.rcParams.update({"font.family":"DejaVu Sans","axes.facecolor":PAPER,"figure.facecolor":PAPER,
  "axes.edgecolor":"#b8ad99","xtick.color":SOFT,"ytick.color":SOFT,"axes.labelcolor":SOFT,
  "axes.spines.top":False,"axes.spines.right":False})
def arrow(ax,xy0,xy1,rad=0.3,color=INK):
    ax.add_patch(FancyArrowPatch(xy0,xy1,connectionstyle=f"arc3,rad={rad}",arrowstyle="-|>",mutation_scale=12,lw=1.1,color=color))
# ---------- Fig 1 ----------
x=d.TML.clip(lower=0.01); y=d.CVCM.clip(lower=0.005)
fig,ax=plt.subplots(figsize=(10,6.6),dpi=160)
fig.subplots_adjust(left=0.09,right=0.97,top=0.80,bottom=0.12)
ax.add_patch(Rectangle((0.01,0.005),0.99,0.095,facecolor=BOX,edgecolor="none",zorder=0))
ax.plot([0.01,1,1],[0.1,0.1,0.005],color=INK,lw=1.4,zorder=3)
ax.scatter(x[~sil],y[~sil],s=5,c=NAVY,alpha=0.22,lw=0,zorder=1)
ax.scatter(x[sil],y[sil],s=6,c=ORANGE,alpha=0.5,lw=0,zorder=2)
ax.set(xscale="log",yscale="log",xlim=(0.01,100),ylim=(0.005,100))
ax.set_xlabel("total mass loss, TML %",fontsize=10); ax.set_ylabel("condensables, CVCM %",fontsize=10)
ax.set_xticks([0.01,0.1,1,10,100],["0.01","0.1","1","10","100"]); ax.set_yticks([0.01,0.1,1,10,100],["0.01","0.1","1","10","100"])
ax.text(0.013,0.06,"the pass box",color=INK,**HAND)
ax.text(0.013,0.03,f"{d['pass'].mean():.1%} of tests end up here",color=INK,family="Caveat",fontsize=15)
ax.text(0.03,1.6,"silicones (orange):\nlow mass loss (median 0.49 %),\nyet 55 % fail on residue",color=ORANGE,**HAND)
arrow(ax,(0.2,1.0),(0.55,0.32),rad=0.25,color=ORANGE)
ax.text(8,0.011,"too much mass loss,\ncondensables fine",color=SOFT,family="Caveat",fontsize=15)
fig.text(0.09,0.93,"12,852 vacuum tests. Fewer than half pass.",fontfamily="Lora",fontsize=19,fontweight="bold",color=INK)
fig.text(0.09,0.875,"Every material NASA Goddard has run through ASTM E595, by mass lost and residue collected",fontfamily="Lora",fontstyle="italic",fontsize=11.5,color=SOFT)
fig.text(0.09,0.025,"Pass = TML ≤ 1.0 % and CVCM ≤ 0.10 %. Zeros drawn at the axis floor. Data: NASA GSFC Outgassing Database.",fontsize=8,color=SOFT)
fig.savefig("fig1_pass_box.png"); plt.close(fig)
# ---------- Fig 2: dumbbell ----------
fp=fam.sort_values("pass_rate",ascending=True).reset_index(drop=True)
fig,ax=plt.subplots(figsize=(10,6.8),dpi=160)
fig.subplots_adjust(left=0.24,right=0.86,top=0.80,bottom=0.12)
yy=np.arange(len(fp))
for i,r in fp.iterrows():
    ax.plot([r.fail_tml*100,r.fail_cvcm*100],[i,i],color="#c9bfae",lw=2.2,zorder=1,solid_capstyle="round")
ax.scatter(fp.fail_tml*100,yy,s=90,c=NAVY,zorder=3,edgecolor=PAPER,linewidth=1.5)
ax.scatter(fp.fail_cvcm*100,yy,s=90,c=ORANGE,zorder=3,edgecolor=PAPER,linewidth=1.5)
ax.set_yticks(yy,[f"{f}" for f in fp.family],fontsize=10.5,color=INK)
ax.tick_params(axis="y",length=0)
ax.set_xlim(0,100); ax.set_xticks([0,25,50,75,100],["0%","25%","50%","75%","100%"]); ax.xaxis.grid(True,color="#e4dccd"); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.set_xlabel("share of that family's tests that fail the limit",fontsize=10)
for i,r in fp.iterrows():
    ax.text(103,i,f"{r.pass_rate:.0%}",va="center",fontsize=10.5,color=INK,fontweight="bold")
    ax.text(112,i,f"n={r.n:,}",va="center",fontsize=8.5,color=SOFT)
ax.text(103,len(fp)-0.3,"pass",fontsize=9,color=SOFT,va="bottom")
top=len(fp)-1; r=fp.iloc[top]
ax.text(r.fail_tml*100-1,top+0.45,"fails on mass loss",color=NAVY,ha="right",**HAND)
ax.text(r.fail_cvcm*100+1,top+0.45,"fails on condensables",color=ORANGE,ha="left",**HAND)
si=fp.index[fp.family=="Silicone"][0]; ny=fp.index[fp.family=="Nylon"][0]
ax.text(63,si-0.15,"widest gap toward\ncondensables",color=ORANGE,family="Caveat",fontsize=15,va="center")
ax.text(52,ny+0.42,"mass loss, and mostly not water",color=NAVY,family="Caveat",fontsize=15,va="center")
ax.set_ylim(-0.6,len(fp)-0.1)
fig.text(0.04,0.93,"Same test, different ways to fail",fontfamily="Lora",fontsize=19,fontweight="bold",color=INK)
fig.text(0.04,0.875,"Ten polymer families, sorted by how often they pass both limits",fontfamily="Lora",fontstyle="italic",fontsize=11.5,color=SOFT)
fig.text(0.04,0.025,"Families matched by keyword in material name and usage. A test can fail both limits. Data: NASA GSFC Outgassing Database.",fontsize=8,color=SOFT)
fig.savefig("fig2_dumbbell.png"); plt.close(fig)
print("ok")
