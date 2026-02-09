{{
    config(
        materialized='view',
        tags=['staging', 'transactions']
    )
}}

with source as (
    select * from {{ source('raw_financial', 'raw_transactions') }}
),

renamed as (
    select
        -- Primary key
        transaction_id,
        
        -- Transaction details
        transaction_date,
        asset_symbol,
        upper(transaction_type) as transaction_type,
        
        -- Quantities and amounts
        quantity,
        price_per_unit,
        total_amount,
        currency,
        
        -- Additional info
        broker,
        
        -- Metadata
        _airbyte_extracted_at as extracted_at,
        current_timestamp() as dbt_loaded_at
        
    from source
),

normalized as (
    select
        *,
        -- Normalize sign based on transaction type
        case
            when transaction_type in ('BUY', 'TRANSFER_IN') then abs(quantity)
            when transaction_type in ('SELL', 'TRANSFER_OUT') then -abs(quantity)
            else quantity
        end as signed_quantity,
        
        case
            when transaction_type in ('BUY', 'FEE') then -abs(total_amount)
            when transaction_type in ('SELL', 'DIVIDEND') then abs(total_amount)
            else total_amount
        end as signed_amount,
        
        -- Categorize transactions
        case
            when transaction_type in ('BUY', 'SELL') then 'TRADE'
            when transaction_type in ('DIVIDEND') then 'INCOME'
            when transaction_type in ('FEE') then 'EXPENSE'
            when transaction_type in ('TRANSFER_IN', 'TRANSFER_OUT') then 'TRANSFER'
            else 'OTHER'
        end as transaction_category
        
    from renamed
),

final as (
    select
        -- Keys
        transaction_id,
        
        -- Dimensions
        transaction_date,
        asset_symbol,
        transaction_type,
        transaction_category,
        currency,
        broker,
        
        -- Original metrics
        quantity,
        price_per_unit,
        total_amount,
        
        -- Normalized metrics
        signed_quantity,
        signed_amount,
        
        -- Calculated fields
        case
            when quantity != 0 
            then abs(total_amount) / abs(quantity)
            else price_per_unit
        end as effective_price_per_unit,
        
        -- Metadata
        extracted_at,
        dbt_loaded_at
        
    from normalized
)

select * from final
