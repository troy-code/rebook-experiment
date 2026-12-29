# One-tap rebook: a B2B SaaS A/B test (synthetic data)

**Question:** should a business-travel platform launch a one-tap rebooking prompt?
**Answer:** not yet. See [MEMO.md](MEMO.md).

All data is simulated by `generate_data.py`. The true effects are written in that file, so the analysis can be checked against them.

## Run it
    pip install numpy pandas scipy duckdb
    python generate_data.py
    python analyze.py

## What makes it a SaaS test
- Companies are randomized, not travelers, because coworkers influence each other.
- Account sizes are very uneven, so results are noisy.
- Analyzing individual bookings instead of accounts gives far too many false positives (about 38% instead of 5% in the A/A simulation).
- CUPED uses each account's prior 28 days to cut noise.

## Files
- `sql/` builds one row per account and checks group balance
- `analyze.py` covers sample ratio, power, lift, segments, guardrail and margin

## Limits
Simulated behavior is simpler than real life: no seasonality, novelty effect, account churn or spillover between companies.
