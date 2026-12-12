"""The four code blocks from the Medium article, as one runnable script.

Article: "I Analyzed 12,852 NASA Outgassing Tests in Python. Fewer Than Half Passed."
Run from the repo root:  python snippets.py
"""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

# 1. Load and label pass / fail (NASA screening limits: TML <= 1.0 %, CVCM <= 0.10 %)
df = pd.read_csv("data/outgassing_db.csv")
d = df.dropna(subset=["TML", "CVCM"]).copy()

d["fail_tml"] = d.TML > 1.0
d["fail_cvcm"] = d.CVCM > 0.10
d["pass"] = ~d.fail_tml & ~d.fail_cvcm

print(len(d), f"{d['pass'].mean():.1%}")
# 12852 45.9%

# 2. Tag chemistry with regex and compare failure modes
txt = (d["Sample Material"].fillna("") + " " +
       d["Material Usage"].fillna("")).str.upper()

FAMILIES = {
    "Silicone": r"SILICONE|\bRTV\b|SILOXANE",
    "Nylon": r"NYLON|POLYAMIDE",
    "PTFE / fluoropolymer": r"PTFE|TEFLON|\bFEP\b|\bPFA\b|ETFE|TEFZEL",
}
for name, pattern in FAMILIES.items():
    s = d[txt.str.contains(pattern, regex=True)]
    print(f"{name:22s} n={len(s):5d}  fail TML {s.fail_tml.mean():.0%}  "
          f"fail CVCM {s.fail_cvcm.mean():.0%}  pass {s['pass'].mean():.0%}")
# Silicone               n= 1878  fail TML 30%  fail CVCM 55%  pass 44%
# Nylon                  n=  216  fail TML 86%  fail CVCM 32%  pass 12%
# PTFE / fluoropolymer   n=  384  fail TML 8%  fail CVCM 16%  pass 80%

# 3. How much of the mass loss is water? (TML - WVR = rough non-water loss)
f = d[d.fail_tml & d.WVR.notna()]
print(len(f), f"{((f.TML - f.WVR) <= 1.0).mean():.1%}")
# 4200 27.2%

# 4. How much can a catalog label predict? Random vs grouped splits
d["name"] = d["Sample Material"].str.upper().str.replace(r"\s+", " ", regex=True).str.strip()
X = d[["name"]].assign(Category=d.Category.astype(str), MFR=d.MFR.fillna("UNK"))
y = d["pass"].astype(int)

model = make_pipeline(
    ColumnTransformer([
        ("txt", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                min_df=2, sublinear_tf=True), "name"),
        ("oh", OneHotEncoder(handle_unknown="ignore"), ["Category", "MFR"]),
    ]),
    LogisticRegression(max_iter=3000, C=2.0),
)

for label, cv, groups in [
    ("random",       KFold(5, shuffle=True, random_state=0), None),
    ("unseen name",  GroupKFold(5), d["name"]),
    ("unseen maker", GroupKFold(5), d["MFR"].fillna("UNK")),
]:
    auc = cross_val_score(model, X, y, cv=cv, groups=groups,
                          scoring="roc_auc").mean()
    print(f"{label:12s} AUC {auc:.2f}")
# random       AUC 0.83
# unseen name  AUC 0.82
# unseen maker AUC 0.73
