{{
    config(
        materialized='incremental',
        unique_key='transaction_key',
        on_schema_change='sync_all_columns',
        tags=['marts', 'facts', 'incremental']
    )
}}

with transactions as (
    select * from {{ ref('stg_transactions') }}
    
    {% if is_incremental() %}
    -- Only process new transactions in incremental runs
    where transaction_date > (select max(transaction_date) from {{ this }})
    {% endif %}
),

assets as (
    select * from {{ ref('dim_assets') }}
),

-- Join with dimension to get surrogate keys
enriched as (
    select
        t.*,
        a.asset_key,
        
        -- Get price data for transaction date (for market value at transaction)
        p.close_price as market_price_at_transaction
        
    from transactions t
    left join assets a
        on t.asset_symbol = a.asset_symbol
    left join {{ ref('stg_stock_prices') }} p
        on t.asset_symbol = p.stock_symbol
        and t.transaction_date = p.trading_date
),

-- Calculate additional metrics
metrics as (
    select
        *,
        
        -- Calculate fees (if fee info available in future)
        0 as transaction_fee,  -- Placeholder
        
        -- Calculate market value at transaction
        case
            when transaction_type in ('BUY', 'SELL')
            then quantity * coalesce(market_price_at_transaction, price_per_unit)
            else 0
        end as market_value_at_transaction,
        
        -- Calculate potential gain/loss at transaction (for sells)
        case
            when transaction_type = 'SELL'
            then total_amount - (quantity * price_per_unit)
            else null
        end as realized_gain_loss
        
    from enriched
),

final as (
    select
        -- Surrogate key
        {{ dbt_utils.generate_surrogate_key(['transaction_id']) }} as transaction_key,
        
        -- Foreign keys
        asset_key,
        {{ dbt_utils.generate_surrogate_key(['transaction_date']) }} as date_key,
        
        -- Natural key
        transaction_id,
        
        -- Dimensions (degenerate dimensions - stored in fact)
        transaction_date,
        asset_symbol,
        transaction_type,
        transaction_category,
        currency,
        broker,
        
        -- Metrics
        quantity,
        price_per_unit,
        effective_price_per_unit,
        total_amount,
        signed_quantity,
        signed_amount,
        transaction_fee,
        market_value_at_transaction,
        realized_gain_loss,
        
        -- Metadata
        extracted_at,
        dbt_loaded_at,
        current_timestamp() as dbt_updated_at
        
    from metrics
)

select * from final
