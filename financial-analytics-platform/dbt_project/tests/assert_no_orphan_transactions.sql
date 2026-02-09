-- Test: Ensure all transactions have corresponding assets in dim_assets
-- tests/assert_no_orphan_transactions.sql

{{ config(severity = 'error') }}

select
    t.transaction_id,
    t.asset_symbol,
    t.transaction_date
from {{ ref('fct_transactions') }} t
left join {{ ref('dim_assets') }} a
    on t.asset_symbol = a.asset_symbol
where a.asset_key is null
