# Experiment design: one-tap rebook (synthetic data)

*A design document for a simulated experiment. All data is synthetic, made by `generate_data.py`, and no real company or customer data is used. The results already exist, so this was not written before the test. It records what should be agreed before launch, and it is checked against the results in [MEMO.md](MEMO.md).*

## 1. Problem
- Business travelers often repeat the same trip, such as visits to HQ or a regular customer route.
- There is no one-tap rebook today. Whoever books, the traveler or a booker, re-enters the details every time.
- **Assumption (not measured):** some repeat trips are booked outside our platform, directly with airlines or hotels or through other channels. Re-entering details is one reason. These are bookings, and margin, that we lose.
- Who it affects: travelers and bookers, who lose time, and the platform, which loses on-platform bookings. Business trips happen because the work needs them, so the business cost comes from leakage, not from trips that never happen.

## 2. Hypothesis
If we show a prompt after a completed stay that pre-fills the past trip, repeat trips will be faster to book. Some trips that now leak to other channels will then be booked with us, and bookings and margin per account will rise.

- Feature: a prompt after a completed stay that pre-fills the details of the past trip.
- **Assumption:** the pre-filled details can be updated for new dates, prices and travel policy.
- **Assumption:** leakage exists and friction contributes to it. No real data backs the size of this effect.
- Lifetime value is the long-term goal, but 28 days cannot measure it.

## 3. Metrics
All metrics are measured per account, the unit that was randomized, over the 28-day test window.

- **Primary: bookings per account.** Count of bookings made in the test window, cancelled bookings included. Accounts with no bookings count as zero. CUPED adjusts it using the same account's bookings in the 28 days before the test.
- **Business: net margin per account.** Sum of margin on the account's test-window bookings. Cancelled bookings earn no margin. This is a near-term signal of value, not lifetime value.
- **Guardrail: cancellation rate.** Cancelled bookings divided by all bookings, pooled within each group. The confidence interval uses the delta method, clustered by account.

## 4. Design
- **Unit:** the company account. Coworkers share bookers and policies, so randomizing travelers would let control travelers see the treatment through shared bookers.
- **Assignment:** an independent 50/50 coin flip per account, not a forced even split. 6,000 accounts gave 2,921 control and 3,079 treatment.
- **Eligibility:** all accounts, including those with no bookings. Analysis is intent-to-treat: an account counts whether or not anyone in it saw the prompt.
- **Window:** 28 days from 2026-03-02, plus a 28-day pre-period used only for CUPED.
- **Analysis:** one row per account. Difference in means, with a normal-approximation 95% interval and unequal variances. Analyzing individual bookings instead gives about 38% false positives in an A/A simulation, against a 5% target.
- **Validity check:** sample ratio mismatch. Stop and investigate if p < 0.001. The observed p = 0.041 is noted but not acted on.

## 5. Power
- **Smallest lift worth shipping: 3%.** This is a judgment call, with no cost or revenue data behind it.
- **Detectable lift** (80% power, 5% significance, from pre-period data only): 13.8% with the plain analysis, about 7.2% with CUPED. The CUPED estimate assumes a 0.85 correlation between periods. The observed correlation was 0.90.
- **The test was underpowered for 3%.** Detecting 3% would need roughly (7.2 / 3)² ≈ 5.8 times as many accounts, about 35,000, at the same window. That is why a +4.1% result is inconclusive.
- A retest needs more accounts, a longer window, or both. Size it again from pre-period data before launch.

## 6. Decision rules
Fixed before looking at results. All intervals are 95%.

- **Ship:** the bookings interval is above zero, the margin point estimate is zero or higher, and the upper bound for the cancellation increase is under 1.5 points.
- **Stop:** the whole cancellation interval is above 1.5 points, or the bookings interval rules out a 3% lift (upper bound under 3%).
- **Retest:** anything else, including a result that isn't statistically significant but could still be a worthwhile lift.
- **The 1.5-point cancellation limit is a judgment call.** On an 8.3% baseline it allows roughly an 18% relative rise. The stop rule is deliberately lenient: it stops only once harm above the limit is clear.
- **Retest scope:** the same feature, on all eligible accounts, with a longer window or more accounts. Subgroups and design changes are follow-up ideas, not the retest.

## 7. Risks
The simulation includes none of these. They are limits on what this test can show.

- **Novelty:** early curiosity can inflate the lift in the first weeks. Comparing weeks 1–2 with weeks 3–4 would show this; `analyze.py` does not do that.
- **Seasonality:** one March window. Both groups see the same calendar, so the comparison is fair, but the result may not hold for other months.
- **Trips moved earlier, not added:** within 28 days, a rebook that only moves a planned trip earlier looks the same as a new trip. Telling them apart needs a follow-up window after the test or a long-term holdout. This test cannot tell them apart.
- **Accidental bookings:** one-tap makes mistaken bookings easier, which fits the cancellation increase. A confirmation step is a follow-up idea, and it would be a different treatment.
- **Spillover:** travelers who work across companies could carry the habit into control accounts. This would shrink the measured lift.
