"""Run: python generate_data.py && python analyze.py"""
import duckdb
import numpy as np
from scipy import stats

con = duckdb.connect()
for t in ["accounts", "bookings"]:
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('data/{t}.csv')")
con.execute(open("sql/01_account_metrics.sql").read())
df = con.execute("SELECT * FROM account_metrics ORDER BY account_id").df()


def diff_ci(y, is_t):
    """Treatment minus control, 95% CI and p-value (unequal variances)."""
    t, c = y[is_t], y[~is_t]
    d = t.mean() - c.mean()
    se = np.sqrt(t.var(ddof=1) / len(t) + c.var(ddof=1) / len(c))
    return d, d - 1.96 * se, d + 1.96 * se, 2 * stats.norm.sf(abs(d / se))


def cuped(y, x):
    """Remove the part of y that pre-period behaviour x already predicts."""
    theta = np.cov(x, y)[0, 1] / np.var(x, ddof=1)
    return y - theta * (x - x.mean())


def report(label, y, is_t):
    d, lo, hi, p = diff_ci(y, is_t)
    base = y[~is_t].mean()
    print(f"{label:<22} lift {d/base:+.1%}  95% CI [{lo/base:+.1%}, {hi/base:+.1%}]  p={p:.4f}")


is_t = (df.variant == "treatment").to_numpy()
y = df.test_bookings.to_numpy(float)
x = df.pre_bookings.to_numpy(float)

print("\n== Sanity checks ==")
print(con.execute(open("sql/02_sanity_checks.sql").read()).df().to_string(index=False))
srm_p = stats.chisquare([is_t.sum(), (~is_t).sum()]).pvalue
print(f"Sample ratio mismatch p={srm_p:.3f}  (investigate if < 0.001)")

print("\n== Power: smallest lift detectable (80% power, alpha 0.05) ==")
# uses PRE-period data only, as you would when planning the test
for label, v in [("plain", x), ("with CUPED (approx.)", None)]:
    if v is None:
        # assumption: correlation between adjacent periods, estimate from history
        r = 0.85
        sd = x.std(ddof=1) * np.sqrt(1 - r**2)
    else:
        sd = v.std(ddof=1)
    n = len(x) / 2
    mde = (1.96 + 0.84) * sd * np.sqrt(2 / n) / x.mean()
    print(f"{label:<22} {mde:.1%}")

print("\n== Primary metric: bookings per account ==")
report("plain", y, is_t)
report("CUPED", cuped(y, x), is_t)
print(f"pre/test correlation: {np.corrcoef(x, y)[0,1]:.2f}")

print("\n== By account size (exploratory, CUPED) ==")
for tier in ["small", "mid", "large"]:
    m = (df.size_tier == tier).to_numpy()
    report(f"{tier} (n={m.sum()})", cuped(y[m], x[m]), is_t[m])

# Is the difference BETWEEN tiers bigger than chance? Compare the three lifts.
lifts, ses = [], []
for tier in ["small", "mid", "large"]:
    m = (df.size_tier == tier).to_numpy()
    yy = cuped(y[m], x[m])
    d, lo, hi, _ = diff_ci(yy, is_t[m])
    base = yy[~is_t[m]].mean()
    lifts.append(d / base)
    ses.append((hi - lo) / (2 * 1.96) / base)
lifts, w = np.array(lifts), 1 / np.array(ses) ** 2
q = np.sum(w * (lifts - np.sum(w * lifts) / w.sum()) ** 2)
print(f"test that lifts differ by tier: p={stats.chi2.sf(q, df=2):.3f}")

print("\n== Guardrail: cancellation rate (ship only if CI upper bound < +1.5 pts) ==")
# ratio metric clustered by account -> delta method
def ratio(mask):
    a, b = df.test_cancels[mask].to_numpy(float), df.test_bookings[mask].to_numpy(float)
    r = a.sum() / b.sum()
    se = np.std(a - r * b, ddof=1) / (b.mean() * np.sqrt(len(a)))
    return r, se

(rt, st), (rc, sc) = ratio(is_t), ratio(~is_t)
d, se = rt - rc, np.hypot(st, sc)
print(f"control {rc:.2%}  treatment {rt:.2%}  diff {d*100:+.2f} pts  "
      f"95% CI [{(d-1.96*se)*100:+.2f}, {(d+1.96*se)*100:+.2f}]")

print("\n== Business metric: net margin per account ==")
report("CUPED", cuped(df.test_margin.to_numpy(float), x), is_t)

print("\n== Why not test per booking? 1,000 fake (A/A) splits of accounts ==")
rng = np.random.default_rng(1)
pre = con.execute("""SELECT account_id, COUNT(*) n, SUM(revenue_usd) s, SUM(revenue_usd**2) ss
                     FROM bookings WHERE booked_at < TIMESTAMP '2026-03-02'
                     GROUP BY 1 ORDER BY 1""").df()
n, s, ss = pre.n.to_numpy(float), pre.s.to_numpy(), pre.ss.to_numpy()
wrong = right = 0
for _ in range(1000):
    g = rng.random(len(pre)) < 0.5
    means, naive_var, clus_var = [], [], []
    for m in (g, ~g):
        N, mean = n[m].sum(), s[m].sum() / n[m].sum()
        means.append(mean)
        naive_var.append((ss[m].sum() / N - mean**2) / N)
        clus_var.append(np.var(s[m] - mean * n[m], ddof=1) / (n[m].mean()**2 * m.sum()))
    gap = abs(means[0] - means[1])
    wrong += gap > 1.96 * np.sqrt(sum(naive_var))
    right += gap > 1.96 * np.sqrt(sum(clus_var))
print(f"False positives, revenue per booking: per-booking test {wrong/10:.1f}%, "
      f"account-clustered {right/10:.1f}%  (target 5%)")
