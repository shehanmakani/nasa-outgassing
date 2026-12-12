# NASA outgassing database: which spacecraft materials fail in vacuum

Write-up on Medium: *I Analyzed 12,852 NASA Outgassing Tests in Python. Fewer Than Half Passed.* (link to be added once published)

Exploratory analysis of NASA Goddard's public Outgassing Database (ASTM E595 test results).

- `nasa_outgassing_eda.ipynb`: full analysis, executed, with outputs
- `snippets.py`: the four code blocks from the Medium article as one script (`python snippets.py`)
- `data/outgassing_db.csv`: the data, as downloaded from data.gov ("Outgassing Db", NASA). U.S. Government work.
  Source: https://data.nasa.gov/docs/legacy/Outgassing_Db/Outgassing_Db_rows.csv
- `figures/`: the two charts used in the write-up

## Reproduce

```bash
pip install pandas numpy matplotlib scikit-learn jupyter
jupyter nbconvert --to notebook --execute nasa_outgassing_eda.ipynb
```

## Notes

- Pass = TML ≤ 1.0 % and CVCM ≤ 0.10 % (NASA's classic low-outgassing screening limits).
- The CSV has numeric category codes without a lookup table; category names in the notebook are inferred from the most common `Material Usage` values per code, and the notebook prints that evidence.
- Polymer families are keyword matches on material name and usage text.
- Repeat tests of the same material name can differ in lot, cure or preparation.

## Article figures

`figures/fig1_pass_box.png`, `figures/fig2_dumbbell.png` and the animated cover are the styled versions used in the Medium article. Rebuild them from the `styled/` folder:

```bash
cd styled && python charts.py && python cover.py
```
