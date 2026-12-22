# Do women earn more than men? The gender pay gap in Hungary, the EU and the US

**A data story with 17 interactive charts, built on official Eurostat and OECD statistics. It examines a common claim, shows why the answer depends on what you measure, and estimates what closing the gap costs a company.**

**▶ Live page: [csepimarci.github.io/gender-pay-gap](https://csepimarci.github.io/gender-pay-gap/)**

![The report's opening: headline figures for Hungary, the EU and the US](docs/hero.jpg)

## Key findings

- **No, women don't earn more.** Women's average gross hourly pay is **16.9%** below men's in Hungary and **11.1%** below across the EU (2024). In the US, women's median full-time earnings are **17.9%** lower (2025, OECD).
- **Luxembourg is the only EU country where women earn more per hour (−0.8%),** yet women's pensions there are 31.2% lower.
- **The figure depends on the measure.** Hungary's gap ranges from 7.5% (the lowest-paid 10%) to 28.1% (overall earnings, counting hours and employment).
- **The data are noisy.** Hungary's year-to-year changes are about five times larger than the EU's, two of its jumps coincide with method breaks, and 26 of 27 countries' 2024 figures are still provisional.
- **The gap opens with children:** 8.5% for workers under 25 and 21.6% for those aged 35–44 in Hungary.
- **For companies it now has a price.** Under the EU Pay Transparency Directive (2023/970), employers must report their gap, and a gap of 5% or more must be justified or fixed. The report includes a calculator for the cost of closing it.

## What's inside

| Part | Charts |
|---|---|
| **Reading the numbers** | Five questions to ask before quoting a pay gap · one country under six measures (dot plot) · EU ranking · spread between countries (strip plot, band chart over time) · the selection effect (scatter) · long-run trends (OECD 1973–2025, Eurostat 2002–2024) |
| **Noise and human error** | Two official sources disagree · year-to-year changes and method breaks · how many figures are still provisional · five common reading mistakes |
| **Cost to companies** | The Pay Transparency Directive in five steps · calculator for the yearly cost of closing the gap, with a sensitivity chart |
| **Where the gap comes from** | Age · glass ceiling (deciles) · sectors · public vs private employers · part-time work · pensions · the education paradox · what research says about explained and unexplained gaps |

<p>
  <img src="docs/measures.jpg" width="49%" alt="One gap, six measures">
  <img src="docs/spread.jpg" width="49%" alt="Spread of pay gaps across EU countries">
</p>
<p>
  <img src="docs/noise.jpg" width="49%" alt="Noise, breaks and human error">
  <img src="docs/cost.jpg" width="49%" alt="Cost calculator">
</p>

## Data and method

- **Sources:** Eurostat (`sdg_05_20`, `earn_gr_gpgr2`, `earn_gr_gpgr2ag`, `earn_gr_gpgr2ct`, `sdg_05_30`, `ilc_pnp13`, `lfsa_eppga`, `sdg_04_20`, `tqoe1c2`, `earn_gr_goeg`) and the OECD Gender wage gap dataset. Downloaded via their official APIs in December 2026.
- **Pipeline:** [`scripts/download.sh`](scripts/download.sh) fetches the raw data; [`scripts/build_data.py`](scripts/build_data.py) turns the raw downloads into the JSON files in [`data/`](data/). Each file also stores the script's code and its inputs, so every number can be traced back to its source.
- **Calculations in the page:** spread statistics (percentiles, standard deviation), year-to-year changes, the correlation between employment and pay gaps, and the calculator are computed in the browser from those files.
- **Research cited:** Blau & Kahn (2017), *The Gender Wage Gap: Extent, Trends, and Explanations*; Kleven, Landais & Leite-Mariante, *The Child Penalty Atlas* (NBER w31649).
- **Caveats:** most 2024 figures are provisional; Eurostat and OECD measures differ (average hourly pay vs median full-time pay); the latest overall earnings gap is for 2018; the calculator's defaults are assumptions, not data.

## Run it locally

The page loads its data with `fetch`, so open it through a local web server rather than by double-clicking:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000>.

**Tech:** HTML, CSS, JavaScript, [D3.js](https://d3js.org) v7 (bundled in `vendor/`), Python for data preparation.

---

*Author: Márton Csepregi, International Business Economics, ELTE GTK, Budapest. The page was first built as an interactive Claude artifact; `vendor/dash-shim.js` lets the same code run as a static site.*
