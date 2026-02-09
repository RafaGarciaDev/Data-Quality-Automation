{{
    config(
        materialized='view',
        tags=['staging', 'stocks']
    )
}}

with source as (
    select * from {{ source('raw_financial', 'raw_stock_prices') }}
),

renamed as (
    select
        -- Primary keys
        symbol as stock_symbol,
        date as trading_date,
        
        -- Price metrics
        open as open_price,
        high as high_price,
        low as low_price,
        close as close_price,
        
        -- Volume
        volume as trading_volume,
        
        -- Calculated fields
        (high - low) as daily_range,
        (close - open) as daily_change,
        round(((close - open) / nullif(open, 0)) * 100, 2) as daily_change_pct,
        
        -- Metadata
        _airbyte_extracted_at as extracted_at,
        current_timestamp() as dbt_loaded_at
        
    from source
    
    where
        -- Data quality filters
        date is not null
        and symbol is not null
        and close is not null
        and close > 0  -- Ensure positive prices
        and volume >= 0  -- Ensure non-negative volume
),

final as (
    select
        *,
        -- Add data quality flag
        case
            when open_price = 0 or high_price = 0 or low_price = 0 then true
            when high_price < low_price then true
            when close_price < low_price or close_price > high_price then true
            else false
        end as has_data_quality_issues
    from renamed
)

select * from final

-- Filter out records with critical data quality issues
where not has_data_quality_issues
