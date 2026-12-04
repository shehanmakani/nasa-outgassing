import pandas as pd, numpy as np
df=pd.read_csv("../data/outgassing_db.csv")
d=df.dropna(subset=["TML","CVCM"]).copy()
d["fail_tml"]=d.TML>1.0; d["fail_cvcm"]=d.CVCM>0.10; d["pass"]=~d.fail_tml&~d.fail_cvcm
txt=(d["Sample Material"].fillna("")+" "+d["Material Usage"].fillna("")).str.upper()
FAM={"Nylon":r"NYLON|POLYAMIDE","Phenolic":r"PHENOLIC","Polyurethane":r"URETHANE",
"Silicone":r"SILICONE|\bRTV\b|SILOXANE","Polyimide":r"POLYIMIDE|KAPTON|VESPEL","Acrylic":r"ACRYLIC",
"Epoxy":r"EPOXY","Polyester / PET":r"POLYESTER|MYLAR|\bPET\b",
"Fluoroelastomer":r"VITON|FLUOROELASTOMER|FLUOROSILICONE","PTFE / fluoropolymer":r"PTFE|TEFLON|\bFEP\b|\bPFA\b|ETFE|TEFZEL"}
rows=[]
for k,p in FAM.items():
    s=d[txt.str.contains(p,regex=True)]
    rows.append(dict(family=k,n=len(s),pass_rate=s["pass"].mean(),fail_tml=s.fail_tml.mean(),fail_cvcm=s.fail_cvcm.mean(),med_tml=s.TML.median(),med_cvcm=s.CVCM.median()))
fam=pd.DataFrame(rows)
sil=txt.str.contains(FAM["Silicone"],regex=True)
