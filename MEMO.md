# Decision memo: one-tap rebook experiment
*Portfolio exercise on synthetic data. No real company or customer data.*

**Recommendation: do not launch to everyone yet. Add a confirmation step and retest with small accounts.**

**Test.** 6,000 company accounts, randomized by account, 28 days. Primary metric: bookings per account. Guardrail: cancellation rate, with a limit of +1.5 points.

**Results**
| Measure | Change (95% CI) | Read |
|---|---|---|
| Bookings per account (CUPED) | +4.1% (-0.1% to +8.3%) | Promising, not conclusive |
| Cancellation rate | +0.67 pts (+0.13 to +1.21) | Real increase, within the limit |
| Net margin per account | +3.7% (-1.8% to +9.3%) | Unknown |
| Small accounts, bookings | +8.2% (+3.1% to +13.3%) | Best lead, exploratory |

**Why not launch**
- The overall interval still includes no effect, and margin is less certain still.
- The test could reliably detect only a lift of about 7% or more, so it was too small for an effect of this size.
- More cancellations are a real cost to travelers and support.
- Small accounts look strongest, but the difference between size tiers could be chance (p = 0.21). Large accounts showed no evidence of benefit.

**Next step.** Add a confirm screen to reduce accidental bookings. Retest on small accounts, with that group and the metric fixed in advance. Detecting a 5% lift needs about twice the small-account data in this test, so plan for more accounts or a longer window.

**Launch if** the bookings interval is above zero, margin is not down, and the cancellation upper bound stays under +1.5 points.

**Caveats.** Group sizes were 2,921 and 3,079 (p = 0.04), above our 0.001 alarm line but worth watching. Four weeks cannot show whether the prompt adds trips or only moves them earlier.
