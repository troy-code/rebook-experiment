-- one row per account: the unit we randomized is the unit we analyze
-- left join keeps accounts with zero bookings (dropping them biases results)
create or replace table account_metrics as
select
    a.account_id
    , a.size_tier
    , a.variant
    , count(case when b.booked_at < '2026-03-02' then 1 end) as pre_bookings
    , count(case when b.booked_at >= '2026-03-02' then 1 end) as test_bookings
    , count(case when b.booked_at >= '2026-03-02' and b.cancelled = 1 then 1 end) as test_cancels
    , coalesce(sum(case when b.booked_at >= '2026-03-02' then b.margin_usd end), 0) as test_margin
from accounts as a
left join bookings as b
    on a.account_id = b.account_id
group by 1, 2, 3
