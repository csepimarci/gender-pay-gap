"""Builds the report's data files (English labels) from official downloads:
Eurostat JSON-stat converted to CSV, and the OECD SDMX CSV. Run: python3 build_data_en.py <raw_dir> <out_dir>"""
import csv, json, sys, os
RAW, OUT = sys.argv[1], sys.argv[2]
CODE = open(__file__).read()
def rd(f): return list(csv.DictReader(open(os.path.join(RAW, f))))
def num(v): return round(float(v), 1)
def save(name, rows, inputs, note):
    meta = [{"label": "build_data_en.py", "value": CODE, "type": "code", "lang": "python"},
            {"label": "Input", "value": inputs}, {"label": "Note", "value": note}]
    json.dump({"rows": rows, "meta": meta}, open(os.path.join(OUT, name + ".json"), "w"), ensure_ascii=False)
    print(name, len(rows))
EU = {"EU27_2020":"EU average","AT":"Austria","BE":"Belgium","BG":"Bulgaria","CY":"Cyprus","CZ":"Czechia","DE":"Germany","DK":"Denmark","EE":"Estonia","EL":"Greece","ES":"Spain","FI":"Finland","FR":"France","HR":"Croatia","HU":"Hungary","IE":"Ireland","IT":"Italy","LT":"Lithuania","LU":"Luxembourg","LV":"Latvia","MT":"Malta","NL":"Netherlands","PL":"Poland","PT":"Portugal","RO":"Romania","SE":"Sweden","SI":"Slovenia","SK":"Slovakia"}

# 1) EU countries, one row each: pay gap 2024, employment gap 2024, pension gap 2025, part-time 2025, public/private gap 2024
g = {(r["geo"], r["time"]): r for r in rd("sdg_05_20.csv")}
e = {(r["geo"], r["time"]): r for r in rd("sdg_05_30.csv") if r["wstatus"] == "EMP"}
pen = {r["geo"]: r for r in rd("ilc_pnp13.csv") if r["time"] == "2025" and r["age"] == "Y_GE65"}
pt = {(r["geo"], r["sex"]): r for r in rd("lfsa_eppga.csv") if r["time"] == "2025" and r["age"] == "Y20-64"}
own = {(r["geo"], r["owner"]): r for r in rd("earn_gr_gpgr2ct.csv") if r["time"] == "2024"}
rows = []
for geo, name in EU.items():
    r = g.get((geo, "2024"))
    if not r: continue
    get = lambda d, k: num(d[k]["value"]) if k in d else None
    rows.append({"geo": geo, "country": name, "gap": num(r["value"]), "flag": r["flag"],
                 "emp_gap": get(e, (geo, "2024")), "pension_gap": get(pen, geo),
                 "parttime_women": get(pt, (geo, "F")), "parttime_men": get(pt, (geo, "M")),
                 "gap_public": get(own, (geo, "PUB")), "gap_private": get(own, (geo, "PRV"))})
save("eu_gap_2024", rows,
     "Eurostat sdg_05_20 (unadjusted gender pay gap 2024), sdg_05_30 (gender employment gap 2024, 20-64), ilc_pnp13 (gender pension gap 2025, 65+), lfsa_eppga (part-time share of employment 2025, 20-64), earn_gr_gpgr2ct (pay gap by public/private ownership 2024)",
     "Flags on the pay gap: p = provisional, e = estimated, d = definition differs. Empty cells: not published.")

# 2) All EU countries over time
rows = [{"geo": r["geo"], "country": EU[r["geo"]], "year": int(r["time"]), "gap": num(r["value"]), "flag": r["flag"]}
        for r in rd("sdg_05_20.csv") if r["geo"] in EU and int(r["time"]) >= 2010]
rows.sort(key=lambda r: (r["geo"], r["year"]))
save("eu_trend_all", rows, "Eurostat sdg_05_20, EU-27 member states and EU average, 2010-2024", "Flag b = break in series, p = provisional, e = estimated.")

# 3) Hungary and EU, full Eurostat series
rows = [{"geo": r["geo"], "name": EU[r["geo"]], "year": int(r["time"]), "gap": num(r["value"]), "flag": r["flag"]}
        for r in rd("sdg_05_20.csv") if r["geo"] in ("HU", "EU27_2020")]
rows.sort(key=lambda r: (r["geo"], r["year"]))
save("eurostat_trend", rows, "Eurostat sdg_05_20", "Flag b = break in series (method change), p = provisional.")

# 4) OECD long-run trend, median full-time earnings
NM = {"USA": "United States", "HUN": "Hungary", "OECD": "OECD average", "EU27": "EU27"}
rows = [{"area": r["REF_AREA"], "name": NM[r["REF_AREA"]], "year": int(r["TIME_PERIOD"]), "gap": num(r["OBS_VALUE"])}
        for r in rd("oecd_gwg.csv") if r["REF_AREA"] in NM and r["AGGREGATION_OPERATION"] == "MEDIAN"]
rows.sort(key=lambda r: (r["area"], r["year"]))
save("oecd_trend", rows, "OECD DSD_EARNINGS@GENDER_WAGE_GAP (median earnings of full-time employees; gap as % of men's median)", "")

# 5) Deciles, latest year, USA and Hungary
DL = {"D1": "Bottom 10% (1st decile)", "MEDIAN": "Median", "D9": "Top 10% (9th decile)"}
rows = []
for a in ("USA", "HUN"):
    s = [r for r in rd("oecd_gwg.csv") if r["REF_AREA"] == a and r["AGGREGATION_OPERATION"] in DL]
    y = max(r["TIME_PERIOD"] for r in s if r["AGGREGATION_OPERATION"] == "D9")
    for k in ("D1", "MEDIAN", "D9"):
        r = next(r for r in s if r["AGGREGATION_OPERATION"] == k and r["TIME_PERIOD"] == y)
        rows.append({"id": a + "_" + k, "area": a, "name": NM[a], "decile": k, "label": DL[k], "year": int(y), "gap": num(r["OBS_VALUE"])})
save("oecd_deciles", rows, "OECD DSD_EARNINGS@GENDER_WAGE_GAP, deciles D1, MEDIAN, D9", "Gap at the same point of men's and women's earnings distributions, full-time employees.")

# 6) Hungary by age, 2024
AG = [("Y_LT25", "Under 25"), ("Y25-34", "25–34"), ("Y35-44", "35–44"), ("Y45-54", "45–54"), ("Y55-64", "55–64"), ("Y_GE65", "65+")]
a = {r["age"]: r for r in rd("earn_gr_gpgr2ag.csv") if r["geo"] == "HU" and r["time"] == "2024"}
rows = [{"age": lab, "order": i, "gap": num(a[k]["value"])} for i, (k, lab) in enumerate(AG) if k in a]
save("hu_age_2024", rows, "Eurostat earn_gr_gpgr2ag (NACE B-S except O), Hungary, 2024", "Provisional (p).")

# 7) Hungary by sector, 2024
SN = {"B":"Mining","C":"Manufacturing","D":"Energy supply","E":"Water & waste","F":"Construction","G":"Wholesale & retail","H":"Transport & storage","I":"Hotels & restaurants","J":"Information & communication","K":"Finance & insurance","L":"Real estate","M":"Professional & scientific","N":"Administrative services","O":"Public administration","P":"Education","Q":"Health & social work","R":"Arts & entertainment","S":"Other services"}
rows = [{"nace": r["nace_r2"], "sector": SN[r["nace_r2"]], "gap": num(r["value"])}
        for r in rd("earn_gr_gpgr2.csv") if r["geo"] == "HU" and r["time"] == "2024" and r["nace_r2"] in SN]
rows.sort(key=lambda r: -r["gap"])
save("hu_sector_2024", rows, "Eurostat earn_gr_gpgr2, Hungary, 2024", "Negative value: women's average hourly pay is higher than men's in that sector.")

# 8) Context indicators, Hungary vs EU
ctx = []
def add(mid, label, geo, val, year, src):
    ctx.append({"id": mid + "_" + geo, "metric": mid, "label": label, "geo": geo, "value": num(val), "year": int(year), "source": src})
for r in rd("sdg_04_20.csv"):
    if r["geo"] in ("HU", "EU27_2020") and r["time"] == "2025" and r["sex"] in ("F", "M"):
        add("degree_" + r["sex"], "Tertiary degree, age 25–34, " + ("women" if r["sex"] == "F" else "men") + " (%)", r["geo"], r["value"], 2025, "Eurostat sdg_04_20")
for r in rd("tqoe1c2.csv"):
    if r["geo"] in ("HU", "EU27_2020") and r["time"] == "2025" and r["age"] == "Y15-64":
        add("managers_women", "Women's share of managers (%)", r["geo"], r["value"], 2025, "Eurostat tqoe1c2")
for r in rd("lfsa_eppga.csv"):
    if r["geo"] in ("HU", "EU27_2020") and r["time"] == "2025" and r["age"] == "Y20-64" and r["sex"] in ("F", "M"):
        add("parttime_" + r["sex"], "Part-time share, age 20–64, " + ("women" if r["sex"] == "F" else "men") + " (%)", r["geo"], r["value"], 2025, "Eurostat lfsa_eppga")
for r in rd("earn_gr_goeg.csv"):
    if r["geo"] in ("HU", "EU27_2020") and r["time"] == "2018":
        add("overall_earnings", "Gender overall earnings gap (%)", r["geo"], r["value"], 2018, "Eurostat earn_gr_goeg")
for r in rd("ilc_pnp13.csv"):
    if r["geo"] in ("HU", "EU27_2020") and r["time"] == "2025" and r["age"] == "Y_GE65":
        add("pension", "Gender pension gap, 65+ (%)", r["geo"], r["value"], 2025, "Eurostat ilc_pnp13")
for r in rd("sdg_05_30.csv"):
    if r["geo"] in ("HU", "EU27_2020") and r["time"] == "2025" and r["wstatus"] == "EMP":
        add("employment", "Gender employment gap, 20–64 (percentage points)", r["geo"], r["value"], 2025, "Eurostat sdg_05_30")
save("context", ctx, "Eurostat sdg_04_20, tqoe1c2, lfsa_eppga, earn_gr_goeg, ilc_pnp13, sdg_05_30", "Hungary (HU) and EU-27 (EU27_2020).")
