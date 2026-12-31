# One-tap rebook: a B2B SaaS A/B test (synthetic data)

*All data is simulated by `generate_data.py`. No real company or customer data is used. The true effects are written in that file, so the analysis can be checked against them.*

## The problem
On a business-travel platform, travelers often repeat the same trip, such as visits to HQ or a regular customer route. Each time, whoever books has to re-enter the details. The working assumption, not measured here, is that this friction pushes some repeat trips off the platform, directly to airlines, hotels or other channels.

The proposed fix is a prompt after a completed stay that pre-fills the past trip. The bet is that faster rebooking brings some of those trips back onto the platform, which raises bookings and margin per account.

## The decision
**Not yet. Retest.** Bookings rose 4.1% (95% CI -0.1% to +8.3%). That is promising but doesn't meet the ship rule. The test could detect only about a 7% lift, but the smallest lift worth shipping is 3%. Cancellations rose 0.67 points, which is within the 1.5-point limit. The next step is to retest the same feature on all eligible accounts, with more accounts or a longer window.

## Where to look next
- [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md): problem, hypothesis, metrics, design, power, decision rules and risks. It is a design document for a simulated experiment, not a plan written before the test.
- [MEMO.md](MEMO.md): results, how they compare with the decision rules, and the recommendation.
- `analyze.py` and `sql/`: the analysis.

## Run it
    pip install numpy pandas scipy duckdb
    python generate_data.py
    python analyze.py

## What makes it a SaaS test
- Companies are randomized, not travelers, because coworkers share bookers and policies.
- Account sizes are very uneven, so results are noisy.
- Analyzing individual bookings instead of accounts gives far too many false positives (about 38% instead of 5% in the A/A simulation).
- CUPED uses each account's prior 28 days to cut noise.

## Files
- `generate_data.py` simulates accounts and bookings
- `sql/` builds one row per account and checks group balance
- `analyze.py` covers sample ratio, power, lift, segments, guardrail and margin

## Limits
Simulated behavior is simpler than real life: no seasonality, novelty effect, account churn, spillover between companies, or leakage to other channels. The simulation adds bookings directly, so it can't test the leakage mechanism the hypothesis depends on.
