# Decision memo: one-tap rebook experiment
*Portfolio exercise on synthetic data. No real company or customer data. Design and decision rules: [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md).*

**Recommendation: do not launch yet. Retest the same feature on all eligible accounts, with more accounts or a longer window.**

**Test.** 6,000 company accounts, randomized by account, 28 days. Primary metric: bookings per account. Business metric: net margin per account. Guardrail: cancellation rate, with a limit of +1.5 points (a judgment call). Smallest lift worth shipping: 3% (an assumption).

**Results**
| Measure | Change (95% CI) | Read |
|---|---|---|
| Bookings per account (CUPED) | +4.1% (-0.1% to +8.3%) | Promising, not conclusive |
| Cancellation rate | +0.67 pts (+0.13 to +1.21) | Real increase, within the limit |
| Net margin per account | +3.7% (-1.8% to +9.3%) | Point estimate positive, uncertain |
| Small accounts, bookings | +8.2% (+3.1% to +13.3%) | Exploratory only |

**What the decision rules say: retest.**
- Ship needs the bookings interval above zero. It is not (-0.1% to +8.3%).
- Stop needs cancellations clearly above 1.5 points, or a bookings interval that rules out 3%. Neither happened.
- Margin (point estimate at least zero) and the cancellation guardrail both pass.

**Why the test fell short.** It could reliably detect only a lift of about 7% or more, but the smallest lift worth shipping is 3%. A +4.1% result is in the range it could not settle.

**Next step.** Retest the same feature on all eligible accounts with the same metrics and rules. Detecting 3% needs roughly six times the data in this test, about 35,000 accounts at a 28-day window, so plan for more accounts, a longer window, or both. Size it again from pre-period data before launch.

**Follow-up ideas, not the retest**
- Small accounts looked strongest, but the difference between size tiers could be chance (p = 0.21). Large accounts showed no evidence of benefit.
- A confirmation step might cut accidental bookings and cancellations. It would be a different feature and would need its own test.

**Caveats.** Group sizes were 2,921 and 3,079 (p = 0.04), above our 0.001 alarm line but worth watching. Four weeks cannot show whether the prompt adds trips or only moves them earlier. The leakage the feature is meant to recapture is an assumption, not a measurement.
