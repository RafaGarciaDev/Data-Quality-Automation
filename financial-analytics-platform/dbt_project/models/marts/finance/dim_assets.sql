{{
    config(
        materialized='table',
        tags=['marts', 'dimension']
    )
}}

with stock_data as (
    select distinct
        stock_symbol as asset_symbol,
        'STOCK' as asset_type
    from {{ ref('stg_stock_prices') }}
),

crypto_data as (
    select distinct
        symbol as asset_symbol,
        'CRYPTO' as asset_type
    from {{ source('raw_financial', 'raw_crypto_prices') }}
),

transaction_data as (
    select distinct
        asset_symbol,
        case
            when asset_symbol like '%-%' then 'BOND'
            when asset_symbol in ('BTC', 'ETH', 'BNB', 'ADA', 'SOL') then 'CRYPTO'
            else 'STOCK'
        end as asset_type
    from {{ ref('stg_transactions') }}
),

-- Union all asset sources
all_assets as (
    select * from stock_data
    union distinct
    select * from crypto_data
    union distinct
    select * from transaction_data
),

-- Enrich with asset classification
enriched as (
    select
        asset_symbol,
        asset_type,
        
        -- Infer asset class
        case
            when asset_type = 'STOCK' then
                case
                    when asset_symbol in ('SPY', 'QQQ', 'DIA', 'IWM') then 'ETF'
                    when asset_symbol like '%.%' then 'FOREIGN_STOCK'
                    else 'STOCK'
                end
            when asset_type = 'CRYPTO' then 'CRYPTOCURRENCY'
            when asset_type = 'BOND' then 'FIXED_INCOME'
            else 'OTHER'
        end as asset_class,
        
        -- Infer sector (simplified, would need external data for accuracy)
        case
            when asset_symbol in ('AAPL', 'MSFT', 'GOOGL', 'META', 'NVDA') then 'Technology'
            when asset_symbol in ('JPM', 'BAC', 'GS', 'MS') then 'Financials'
            when asset_symbol in ('JNJ', 'PFE', 'UNH', 'ABBV') then 'Healthcare'
            when asset_symbol in ('XOM', 'CVX', 'COP') then 'Energy'
            when asset_symbol in ('AMZN', 'WMT', 'HD', 'NKE') then 'Consumer'
            else 'Other'
        end as sector,
        
        -- Trading venue
        case
            when asset_type = 'CRYPTO' then 'CRYPTO_EXCHANGE'
            when asset_symbol like '%.%' then 'INTERNATIONAL'
            else 'US_EXCHANGE'
        end as trading_venue,
        
        -- Metadata
        current_timestamp() as dbt_loaded_at
        
    from all_assets
),

final as (
    select
        -- Primary key
        {{ dbt_utils.generate_surrogate_key(['asset_symbol']) }} as asset_key,
        
        -- Natural key
        asset_symbol,
        
        -- Attributes
        asset_type,
        asset_class,
        sector,
        trading_venue,
        
        -- Metadata
        dbt_loaded_at,
        
        -- SCD Type 1 (always current)
        true as is_current
        
    from enriched
)

select * from final
