-- Test: Ensure no negative prices in stock data
-- tests/assert_positive_prices.sql

{{ config(severity = 'error') }}

select
    stock_symbol,
    trading_date,
    close_price
from {{ ref('stg_stock_prices') }}
where close_price <= 0
