-- group sizes and pre-period balance: neither should differ meaningfully
select
    variant
    , count(*) as accounts
    , round(avg(pre_bookings), 3) as avg_pre_bookings
    , round(avg(case when size_tier = 'large' then 1 else 0 end), 4) as share_large
from account_metrics
group by 1
order by 1
