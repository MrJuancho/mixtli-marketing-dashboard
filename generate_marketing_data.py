"""
Synthetic cross-channel marketing dataset for the Improvado TCS assignment.

Fictional advertiser: a cloud-storage app (personal + business plans).
Grain: one row per day x ad set, 2025-01-01 .. 2026-11-30 (last complete month).

Only additive metrics are stored (impressions, clicks, spend, conversions,
video_views). Ratios (CTR, CPC, CPM, conversion rate) are computed in the BI
tool as SUM(x) / SUM(y), never averaged row by row.

Pipeline per ad set and day:
  1. Ad-set profile (catalog): base volume, CTR, price (CPM or CPC), CVR, view rate
  2. Daily multipliers: growth trend x weekday x annual season x Black Friday x noise
  3. Volume:
       - CPM-billed (programmatic, paid social): budget-driven
             spend_target -> impressions = spend / CPM * 1000
       - CPC-billed (paid search): demand-driven
             impressions from search demand, spend = clicks * CPC
       - Organic: impressions from reach, spend = 0
  4. Funnel with binomial draws: clicks ~ Bin(impressions, CTR),
     conversions ~ Bin(clicks, CVR), video_views ~ Bin(impressions, view rate)
"""

import numpy as np
import pandas as pd

ADVERTISER = "Mixtli"           # fictional brand name ("cloud" in Nahuatl), used only in docs/video
SEED = 42                       # fixed seed -> same dataset every run
START, END = "2025-01-01", "2026-11-30"
OUT_CSV = "marketing_data_2025_2026.csv"

rng = np.random.default_rng(SEED)
dates = pd.date_range(START, END, freq="D")

# --------------------------------------------------------------------------
# 1. Catalog: channel -> data source -> campaign -> ad set
#    base   = daily budget in USD (cpm billing) or daily impressions (cpc/organic)
#    ctr    = click-through rate, price = CPM (cpm) or CPC (cpc) in USD
#    cvr    = conversions / clicks, vtr = video views / impressions
# --------------------------------------------------------------------------
SIZMEK = "Amazon Ad Server (Sizmek)"
STACK = "StackAdapt"
DV360 = "Google Display & Video 360"
SA360 = "Google Search Ads 360"
BING = "Bing Ads (Microsoft Advertising)"
FB = "Facebook"
LI = "LinkedIn Ads"

def adset(channel, source, campaign, ad_set, objective, fmt, billing, base,
          ctr, price=0.0, cvr=0.0, vtr=0.0, start=START, end=END,
          growth=0.10, ramp=None, seasonal=True, bf_boost=0.0):
    return dict(channel=channel, data_source=source, campaign=campaign,
                ad_set=ad_set, campaign_objective=objective, ad_format=fmt,
                billing=billing, base=base, ctr=ctr, price=price, cvr=cvr,
                vtr=vtr, start=start, end=end, growth=growth, ramp=ramp,
                seasonal=seasonal, bf_boost=bf_boost)

CATALOG = []

# ---- Programmatic (CPM billed, budget-driven) ----
for a in ["Prospecting - In-Market", "Prospecting - Contextual"]:
    CATALOG.append(adset("Programmatic", SIZMEK, "Always-On Display", a,
                         "Awareness", "Display", "cpm", 2200, 0.0012, 5.5, 0.008))
for yr, s, e in [(2025, "2025-11-03", "2025-12-31"), (2026, "2026-11-02", "2026-12-31")]:
    for a, ctr, cvr in [("Retargeting - Site Visitors", 0.0030, 0.025),
                        ("Prospecting - Lookalike", 0.0018, 0.012)]:
        CATALOG.append(adset("Programmatic", SIZMEK, f"Holiday Sale {yr} - Display", a,
                             "Conversion", "Display", "cpm", 3000, ctr, 7.0, cvr,
                             start=s, end=e, seasonal=False, bf_boost=0.5))
# StackAdapt: small in 2025, scaled up through 2026 (planted finding #2)
for a in ["Native - Tech Readers", "Native - Productivity"]:
    CATALOG.append(adset("Programmatic", STACK, "Native - Prospecting", a,
                         "Consideration", "Native", "cpm", 900, 0.0032, 8.0, 0.014,
                         growth=0.0, ramp=("2026-01-01", "2026-11-30", 3.0)))
CATALOG.append(adset("Programmatic", STACK, "CTV - Brand Awareness", "CTV - Streaming Apps",
                     "Awareness", "CTV", "cpm", 2500, 0.00005, 30.0, 0.0, vtr=0.93,
                     start="2026-03-01", growth=0.0, ramp=("2026-03-01", "2026-11-30", 1.6)))
for a in ["In-Stream - Tech Enthusiasts", "In-Stream - Small Business"]:
    CATALOG.append(adset("Programmatic", DV360, "YouTube - Brand Video", a,
                         "Awareness", "Video", "cpm", 1800, 0.0040, 10.0, 0.006, vtr=0.28))
# Open Web Display: big spend, very low CTR (planted finding #1)
for a in ["Run of Network", "Broad Audience"]:
    CATALOG.append(adset("Programmatic", DV360, "Open Web Display", a,
                         "Awareness", "Display", "cpm", 1300, 0.0004, 6.0, 0.005,
                         start="2025-07-01", growth=0.0, ramp=("2025-07-01", "2026-06-30", 1.6)))

# ---- Paid Search (CPC billed, demand-driven) ----
for a, imp, ctr, cpc, cvr in [("Brand - Exact", 14000, 0.10, 1.10, 0.09),
                              ("Brand - Phrase", 8000, 0.07, 1.40, 0.07)]:
    CATALOG.append(adset("Paid Search", SA360, "Brand Search", a, "Conversion",
                         "Search", "cpc", imp, ctr, cpc, cvr, bf_boost=0.6))
for a, imp, ctr, cpc in [("Online Storage", 32000, 0.040, 3.20),
                         ("File Backup", 22000, 0.042, 3.00),
                         ("File Sharing", 18000, 0.036, 3.40)]:
    CATALOG.append(adset("Paid Search", SA360, "Generic - Cloud Storage", a, "Conversion",
                         "Search", "cpc", imp, ctr, cpc, 0.035, bf_boost=0.6))
CATALOG.append(adset("Paid Search", SA360, "Competitor Conquesting", "Competitor Brands",
                     "Conversion", "Search", "cpc", 16000, 0.025, 4.80, 0.018,
                     start="2025-04-01", bf_boost=0.4))
# Bing: ~35% cheaper clicks, similar CVR, small share of budget (planted finding #3)
CATALOG.append(adset("Paid Search", BING, "Brand Search - Bing", "Brand - Exact",
                     "Conversion", "Search", "cpc", 5000, 0.09, 0.75, 0.09, bf_boost=0.6))
for a, imp, ctr, cpc in [("Online Storage", 14000, 0.036, 2.05),
                         ("File Backup", 10000, 0.038, 1.95)]:
    CATALOG.append(adset("Paid Search", BING, "Generic - Bing", a, "Conversion",
                         "Search", "cpc", imp, ctr, cpc, 0.034, bf_boost=0.6))

# ---- Paid Social (CPM billed, budget-driven) ----
for a, fmt in [("LAL 1% - Subscribers", "Social Image"), ("Interest - Productivity", "Social Image")]:
    CATALOG.append(adset("Paid Social", FB, "Prospecting - Lookalikes", a, "Consideration",
                         fmt, "cpm", 2000, 0.011, 11.0, 0.025, bf_boost=0.4))
for a in ["Website Visitors 30d", "Pricing Page Visitors"]:
    CATALOG.append(adset("Paid Social", FB, "Retargeting - Site Visitors", a, "Conversion",
                         "Social Image", "cpm", 800, 0.018, 14.0, 0.06, bf_boost=0.4))
for yr, s, e in [(2025, "2025-11-17", "2025-12-02"), (2026, "2026-11-16", "2026-11-30")]:
    CATALOG.append(adset("Paid Social", FB, f"Black Friday {yr}", "Video - Broad",
                         "Conversion", "Social Video", "cpm", 4000, 0.013, 16.0, 0.04,
                         vtr=0.35, start=s, end=e, seasonal=False, bf_boost=0.8))
    CATALOG.append(adset("Paid Social", FB, f"Black Friday {yr}", "Image - Retargeting",
                         "Conversion", "Social Image", "cpm", 4000, 0.017, 16.0, 0.06,
                         start=s, end=e, seasonal=False, bf_boost=0.8))
for a in ["IT Decision Makers", "SMB Owners"]:
    CATALOG.append(adset("Paid Social", LI, "Teams Plan - Lead Gen", a, "Conversion",
                         "Social Image", "cpm", 1500, 0.0055, 42.0, 0.08))
CATALOG.append(adset("Paid Social", LI, "Thought Leadership - Video", "IT Professionals",
                     "Awareness", "Social Video", "cpm", 1000, 0.0040, 30.0, 0.02, vtr=0.22))

# ---- Organic (no spend; platforms attribute no conversions to organic posts) ----
CATALOG += [
    adset("Organic", FB, "Organic Page Posts", "Image Posts", "Awareness",
          "Organic Post", "organic", 12000, 0.012, growth=0.15),
    adset("Organic", FB, "Organic Page Posts", "Video Posts", "Awareness",
          "Organic Video", "organic", 8000, 0.008, vtr=0.30, growth=0.15),
    adset("Organic", LI, "Organic Company Page", "Company Updates", "Awareness",
          "Organic Post", "organic", 6000, 0.009, growth=0.15),
    adset("Organic", LI, "Organic Company Page", "Video Posts", "Awareness",
          "Organic Video", "organic", 3000, 0.006, vtr=0.25, growth=0.15),
]

# --------------------------------------------------------------------------
# 2. Daily multipliers
# --------------------------------------------------------------------------
def monthly_curve(values):
    """Smoothly interpolate 12 monthly factors (placed mid-month) to every date."""
    doy = dates.dayofyear.values
    mid = np.array([15, 45, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349])
    xp = np.concatenate([mid - 365, mid, mid + 365])
    fp = np.tile(values, 3)
    return np.interp(doy, xp, fp)

#                         Jan   Feb   Mar   Apr   May   Jun   Jul   Aug   Sep   Oct   Nov   Dec
BUDGET_SEASON = monthly_curve([0.92, 0.90, 0.97, 0.98, 1.00, 0.96, 0.92, 0.95, 1.04, 1.06, 1.18, 1.08])
DEMAND_SEASON = monthly_curve([1.08, 1.00, 1.00, 0.97, 0.96, 0.92, 0.90, 0.95, 1.03, 1.02, 1.15, 1.05])
CPM_INFLATION = monthly_curve([0.88, 0.90, 0.95, 0.98, 1.00, 1.00, 0.98, 1.00, 1.03, 1.08, 1.25, 1.30])
CPC_INFLATION = monthly_curve([0.95, 0.95, 0.97, 0.98, 1.00, 1.00, 0.99, 1.00, 1.02, 1.04, 1.15, 1.12])

# Black Friday / Cyber Monday bump: a bell curve around the BF weekend
BLACK_FRIDAYS = pd.to_datetime(["2025-11-28", "2026-11-27"])
days_to_bf = np.min([np.abs((dates - bf).days) for bf in BLACK_FRIDAYS], axis=0)
BF_BUMP = np.exp(-0.5 * ((days_to_bf - 1.5) / 3.0) ** 2)   # peaks BF..Cyber Monday

#                 Mon   Tue   Wed   Thu   Fri   Sat   Sun
WEEKDAY = {
    "cpc":     np.array([1.05, 1.08, 1.07, 1.04, 0.97, 0.78, 0.81]),  # people search on workdays
    "cpm":     np.array([0.99, 1.00, 1.00, 1.00, 1.01, 1.00, 1.00]),  # budgets pace evenly
    "organic": np.array([1.05, 1.10, 1.08, 1.05, 0.95, 0.85, 0.90]),  # posts go out on weekdays
}
weekday_idx = dates.dayofweek.values
years_elapsed = (dates - pd.Timestamp(START)).days.values / 365.0

def lognormal_noise(sigma, n):
    """Multiplicative noise centred on 1 (always positive)."""
    return rng.lognormal(mean=-0.5 * sigma**2, sigma=sigma, size=n)

def trend_factor(a):
    f = (1 + a["growth"]) ** years_elapsed
    if a["ramp"]:
        r0, r1, target = pd.Timestamp(a["ramp"][0]), pd.Timestamp(a["ramp"][1]), a["ramp"][2]
        t = np.clip((dates - r0).days.values / max((r1 - r0).days, 1), 0, 1)
        f = f * (1 + (target - 1) * t)
    return f

# --------------------------------------------------------------------------
# 3 + 4. Volumes and funnel
# --------------------------------------------------------------------------
frames = []
for a in CATALOG:
    n = len(dates)
    active = (dates >= a["start"]) & (dates <= a["end"])
    bf = 1 + a["bf_boost"] * BF_BUMP

    if a["billing"] == "cpm":
        season = BUDGET_SEASON if a["seasonal"] else 1.0
        spend_target = (a["base"] * trend_factor(a) * season * WEEKDAY["cpm"][weekday_idx]
                        * bf * lognormal_noise(0.08, n))
        cpm = a["price"] * CPM_INFLATION * (1 + 0.15 * BF_BUMP) * lognormal_noise(0.05, n)
        impressions = rng.poisson(spend_target / cpm * 1000)
        spend_from_impressions = True
    else:
        season = DEMAND_SEASON if a["seasonal"] else 1.0
        sigma = 0.10 if a["billing"] == "cpc" else 0.30   # organic reach is spikier
        impressions = rng.poisson(a["base"] * trend_factor(a) * season
                                  * WEEKDAY[a["billing"]][weekday_idx] * bf
                                  * lognormal_noise(sigma, n))
        spend_from_impressions = False

    ctr = np.clip(a["ctr"] * lognormal_noise(0.06, n) * (1 + 0.15 * a["bf_boost"] * BF_BUMP), 0, 1)
    clicks = rng.binomial(impressions, ctr)

    cvr = np.clip(a["cvr"] * lognormal_noise(0.10, n) * (1 + 0.5 * BF_BUMP), 0, 1)
    conversions = rng.binomial(clicks, cvr)

    video_views = rng.binomial(impressions, np.clip(a["vtr"] * lognormal_noise(0.05, n), 0, 1))

    if a["billing"] == "cpm":
        spend = impressions / 1000 * cpm
    elif a["billing"] == "cpc":
        cpc = a["price"] * CPC_INFLATION * lognormal_noise(0.05, n)
        spend = clicks * cpc
    else:
        spend = np.zeros(n)

    df = pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "channel": a["channel"],
        "data_source": a["data_source"],
        "campaign": a["campaign"],
        "ad_set": a["ad_set"],
        "campaign_objective": a["campaign_objective"],
        "ad_format": a["ad_format"],
        "impressions": impressions,
        "clicks": clicks,
        "spend": np.round(spend, 2),
        "conversions": conversions,
        "video_views": video_views,
    })[active]
    frames.append(df)

data = pd.concat(frames, ignore_index=True).sort_values(
    ["date", "channel", "data_source", "campaign", "ad_set"]).reset_index(drop=True)

# Sanity checks: the funnel must be consistent
assert (data.clicks <= data.impressions).all()
assert (data.conversions <= data.clicks).all()
assert (data.video_views <= data.impressions).all()
assert (data.loc[data.channel == "Organic", "spend"] == 0).all()

if __name__ == "__main__":
    data.to_csv(OUT_CSV, index=False)
    n_adsets = data.groupby(["data_source", "campaign", "ad_set"]).ngroups
    print(f"{len(data):,} rows, {n_adsets} ad sets, "
          f"{data.campaign.nunique()} campaigns -> {OUT_CSV}")
