# Mixtli · Cross-Channel Marketing Dashboard

Recreation of an **Executive Summary** marketing dashboard in **Google Data Studio** (formerly Looker Studio), built on a synthetic dataset generated in Python. Technical assignment for the Junior Analyst (Technical Customer Success) role at Improvado.

**Mixtli** ("cloud" in Nahuatl) is a fictional cloud-storage brand with personal and business plans.

- 📊 **Live dashboard:** https://datastudio.google.com/reporting/9dc00fb1-7de8-4a41-be85-d7d2f493b763
- 🎥 **Video walkthrough (1:54):** _add your Loom link here_

---

## What the dashboard shows

| Widget | What it answers |
|---|---|
| Filters: Data Source, Channel, Campaign, Ad Set, date range | Slice every widget at once |
| 8 KPI cards with sparklines (Spend, CPM, CTR, CPC, Video Views, Impressions, Conversions, Conversion Rate) | How are we doing vs. the previous period? Cost cards use inverted colors: cheaper = green |
| Channel, Data Source and Campaign Performance tables | Who drives volume (impressions) and engagement (CTR), and how did that change? |
| Monthly spend by channel (full year 2025) | Seasonal context, independent of the date filter |

Default view: **Jan 1 – Mar 31, 2026** compared with the previous period (the 90 days before).

## Dataset

`marketing_data_2025_2026.csv` contains **19,633 rows**, one per **day × ad set**, from **Jan 1, 2025 to Nov 30, 2026** (last complete month).

| Column | Description |
|---|---|
| `date` | Day (YYYY-MM-DD) |
| `channel` | Programmatic, Paid Search, Paid Social, Organic |
| `data_source` | Amazon Ad Server (Sizmek), StackAdapt, Google Display & Video 360, Google Search Ads 360, Bing Ads (Microsoft Advertising), Facebook, LinkedIn Ads |
| `campaign`, `ad_set` | 20 campaigns, 37 ad sets |
| `campaign_objective` | Awareness, Consideration, Conversion |
| `ad_format` | Display, Native, CTV, Video, Search, Social Image, Social Video, Organic Post, Organic Video |
| `impressions`, `clicks`, `spend`, `conversions`, `video_views` | Additive metrics only |

Ratios are **not stored**. CTR, CPC, CPM and Conversion Rate are calculated in Data Studio as `SUM(x) / SUM(y)`, because averaging row-level ratios gives wrong totals. CPC, CPM and Conversion Rate use paid rows only, so free organic clicks don't distort cost metrics. Organic = organic Facebook and LinkedIn posts: no spend and no attributed conversions.

## How the data is generated

`generate_marketing_data.py` runs four steps for every ad set and day:

1. **Catalog.** Each ad set has a profile based on channel benchmarks: base volume, CTR, price (CPM or CPC), conversion rate and video view rate.
2. **Daily multipliers.** Growth trend × weekday pattern (search drops on weekends) × annual seasonality (Q4 peak, January dip) × Black Friday / Cyber Monday bump × log-normal noise. CPMs inflate ~25–30% and CPCs ~15% in November–December.
3. **Volume.**
   - Programmatic and paid social are **budget-driven**: a daily spend target is turned into impressions via CPM.
   - Paid search is **demand-driven**: impressions follow search demand, and spend = clicks × CPC.
   - Organic has impressions and clicks, but zero spend.
4. **Funnel.** Clicks ~ Binomial(impressions, CTR), conversions ~ Binomial(clicks, CVR), video views ~ Binomial(impressions, view rate). The funnel is always consistent: clicks ≤ impressions, conversions ≤ clicks.

A **fixed random seed** makes the output reproducible: running the script recreates the exact CSV. With a different seed, daily values change but totals and findings hold, because they come from the rules, not from noise.

### Benchmarks used (approximate)

| Type | CTR | Price | CVR (conv/click) |
|---|---|---|---|
| Programmatic display | 0.04–0.3% | CPM $5.5–7 | 0.5–2.5% |
| Native / CTV (StackAdapt) | ~0.3% / ~0% | CPM $8 / $30 | 1.4% / – |
| YouTube video (DV360) | 0.4% | CPM $10 | 0.6% |
| Brand search | 7–10% | CPC $0.75–1.40 | 7–9% |
| Generic / competitor search | 2.5–4.2% | CPC $1.95–4.80 | 1.8–3.5% |
| Facebook | 1.1–1.8% | CPM $11–16 | 2.5–6% |
| LinkedIn | 0.4–0.55% | CPM $30–42 | 2–8% |

## Findings (Q1 2026 view)

1. **Seasonality, not decline.** Spend is down $1.22M vs. the previous period, but every channel peaks in November. The fair comparison is the same quarter last year. Media got cheaper: CPM is down $3.28.
2. **Open Web Display underperforms.** It is #2 by impressions but has a 0.04% CTR: $301K for 112 conversions, about **$2,700 per conversion** vs. $454 for programmatic overall. Candidate for budget reallocation.
3. **Bing is under-funded.** Bing clicks cost **38% less** than Google ($1.53 vs. $2.47) at the same conversion rate (5.3% vs. 5.2%), yet Bing gets only **14%** of search spend.
4. **StackAdapt is the fastest-growing source.** Impressions are up 53% vs. the previous period, and spend grew 3.5× (Jan–Nov 2026 vs. Jan–Nov 2025), driven by native scale-up and a CTV launch in March 2026.

## Run it

```bash
pip install -r requirements.txt
python generate_marketing_data.py   # writes marketing_data_2025_2026.csv
python validate_data.py             # funnel checks + the numbers above
```

## Files

| File | Purpose |
|---|---|
| `generate_marketing_data.py` | Generates the dataset |
| `marketing_data_2025_2026.csv` | Generated data, loaded into Google Sheets and connected to Data Studio |
| `validate_data.py` | Sanity checks and the figures behind the findings |
| `requirements.txt` | Python dependencies |
