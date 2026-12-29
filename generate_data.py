"""Simulate a business-travel booking experiment. ALL DATA IS SYNTHETIC.

Story: a "one-tap rebook" prompt is shown after a completed stay.
Companies (accounts) are randomized, not individual travelers, because
coworkers share bookers and policies.

Spoiler warning: the true effects are set below. Analyze first, peek later.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)      # fixed seed = same data every run

N_ACCOUNTS = 6000
PRE_DAYS, TEST_DAYS = 28, 28
TEST_START = pd.Timestamp("2026-03-02")

# --- the hidden truth ----------------------------------------------------
BOOKING_LIFT = {"small": 0.09, "mid": 0.06, "large": 0.02}
CANCEL_INCREASE = 0.008              # one-tap makes mistakes a bit easier

# --- accounts ------------------------------------------------------------
tier = rng.choice(["small", "mid", "large"], N_ACCOUNTS, p=[0.70, 0.24, 0.06])
typical = pd.Series(tier).map({"small": 3, "mid": 10, "large": 40}).to_numpy()
# each account has its own long-run booking rate (a few are very heavy)
base_rate = typical * rng.gamma(shape=1.5, scale=1 / 1.5, size=N_ACCOUNTS)
variant = rng.choice(["control", "treatment"], N_ACCOUNTS)

accounts = pd.DataFrame({
    "account_id": np.arange(1, N_ACCOUNTS + 1),
    "size_tier": tier,
    "variant": variant,
})

# negotiated rates and home cities: some companies always pay more per night
price_level = rng.lognormal(0, 0.25, N_ACCOUNTS)

# --- bookings ------------------------------------------------------------
frames = []
for period, start, days in [("pre", TEST_START - pd.Timedelta(days=PRE_DAYS), PRE_DAYS),
                            ("test", TEST_START, TEST_DAYS)]:
    lam = base_rate * rng.gamma(shape=20, scale=1 / 20, size=N_ACCOUNTS)  # noise
    treated = (variant == "treatment") & (period == "test")
    lam = lam * (1 + treated * pd.Series(tier).map(BOOKING_LIFT).to_numpy())
    n = rng.poisson(lam)
    idx = np.repeat(np.arange(N_ACCOUNTS), n)
    m = len(idx)
    nights = 1 + rng.poisson(1.1, m)
    revenue = np.round(nights * price_level[idx]
                       * rng.lognormal(np.log(165), 0.3, m), 2)
    cancel_p = 0.08 + treated[idx] * CANCEL_INCREASE
    cancelled = (rng.random(m) < cancel_p).astype(int)
    margin = np.round(revenue * rng.normal(0.11, 0.02, m) * (1 - cancelled), 2)
    frames.append(pd.DataFrame({
        "account_id": idx + 1,
        "booked_at": start + pd.to_timedelta(rng.integers(0, days * 24 * 3600, m), unit="s"),
        "nights": nights,
        "revenue_usd": revenue,
        "margin_usd": margin,
        "cancelled": cancelled,
    }))

bookings = pd.concat(frames).sort_values("booked_at").reset_index(drop=True)
bookings.insert(0, "booking_id", np.arange(1, len(bookings) + 1))

accounts.to_csv("data/accounts.csv", index=False)
bookings.to_csv("data/bookings.csv", index=False)
print(f"{len(accounts):,} accounts, {len(bookings):,} bookings")
