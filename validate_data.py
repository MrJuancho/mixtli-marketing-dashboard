"""
Sanity checks and headline numbers for marketing_data_2025_2026.csv.

Ratios follow the same rules as the dashboard:
  CTR             = SUM(clicks) / SUM(impressions)            (all rows)
  CPM, CPC, CVR   = computed on paid rows only (channel != Organic)
"""

import pandas as pd

pd.options.display.float_format = "{:,.2f}".format

d = pd.read_csv("marketing_data_2025_2026.csv", parse_dates=["date"])

# 1. Funnel consistency
assert (d.clicks <= d.impressions).all(), "clicks > impressions"
assert (d.conversions <= d.clicks).all(), "conversions > clicks"
assert (d.video_views <= d.impressions).all(), "video views > impressions"
assert (d.loc[d.channel == "Organic", "spend"] == 0).all(), "organic rows with spend"
print(f"OK  {len(d):,} rows, {d.campaign.nunique()} campaigns, {d.ad_set.nunique()} ad set names")


def kpis(g):
    paid = g[g.channel != "Organic"]
    return pd.Series({
        "spend": g.spend.sum(),
        "impressions": g.impressions.sum(),
        "conversions": g.conversions.sum(),
        "CTR %": 100 * g.clicks.sum() / g.impressions.sum(),
        "CPM": 1000 * paid.spend.sum() / paid.impressions.sum(),
        "CPC": paid.spend.sum() / paid.clicks.sum(),
        "CVR %": 100 * paid.conversions.sum() / paid.clicks.sum(),
    })


def window(start, end):
    return d[(d.date >= start) & (d.date <= end)]


# 2. Dashboard default view: Q1 2026 vs the previous 90 days
q1 = window("2026-01-01", "2026-03-31")
prev = window("2025-10-03", "2025-12-31")
print("\nQ1 2026 vs previous period")
print(pd.DataFrame({"Q1 2026": kpis(q1), "Previous": kpis(prev)}).round(2))

# 3. Findings
prog = q1[q1.channel == "Programmatic"]
owd = prog[prog.campaign == "Open Web Display"]
print(f"\nOpen Web Display: spend ${owd.spend.sum():,.0f}, {owd.conversions.sum()} conversions, "
      f"CTR {100 * owd.clicks.sum() / owd.impressions.sum():.3f}%, "
      f"${owd.spend.sum() / owd.conversions.sum():,.0f} per conversion "
      f"(programmatic: ${prog.spend.sum() / prog.conversions.sum():,.0f})")

search = q1[q1.channel == "Paid Search"]
bing = search[search.data_source.str.startswith("Bing")]
google = search[search.data_source == "Google Search Ads 360"]
cpc = lambda g: g.spend.sum() / g.clicks.sum()
cvr = lambda g: 100 * g.conversions.sum() / g.clicks.sum()
print(f"Bing CPC ${cpc(bing):.2f} vs Google ${cpc(google):.2f} "
      f"({100 * (1 - cpc(bing) / cpc(google)):.0f}% cheaper), CVR {cvr(bing):.2f}% vs {cvr(google):.2f}%, "
      f"Bing share of search spend {100 * bing.spend.sum() / search.spend.sum():.1f}%")

sa = d[d.data_source == "StackAdapt"]
growth = (sa[(sa.date.dt.year == 2026)].spend.sum()
          / sa[(sa.date.dt.year == 2025) & (sa.date.dt.month <= 11)].spend.sum())
print(f"StackAdapt spend Jan-Nov 2026 vs Jan-Nov 2025: {growth:.2f}x")

monthly = d[d.date.dt.year == 2025].groupby(d.date.dt.month).spend.sum()
print(f"Peak month 2025: {monthly.idxmax()} (November = 11)")
