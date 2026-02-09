-- Test: Portfolio weights should sum to approximately 100%
-- tests/assert_portfolio_weights_sum_to_100.sql

{{ config(severity = 'warn') }}

with portfolio_sum as (
    select sum(portfolio_weight_pct) as total_weight
    from {{ ref('metrics_portfolio_summary') }}
)

select *
from portfolio_sum
where 
    total_weight < 99.9 
    or total_weight > 100.1
