{{
    config(
        materialized='ephemeral',
        tags=['intermediate', 'portfolio']
    )
}}

with transactions as (
    select * from {{ ref('stg_transactions') }}
    where transaction_category = 'TRADE'  -- Only BUY/SELL transactions
),

-- Calculate cumulative position for each asset
cumulative_positions as (
    select
        transaction_date,
        asset_symbol,
        transaction_type,
        signed_quantity,
        price_per_unit,
        
        -- Running total of quantity
        sum(signed_quantity) over (
            partition by asset_symbol
            order by transaction_date, transaction_id
            rows between unbounded preceding and current row
        ) as cumulative_quantity,
        
        -- Running total of investment (for cost basis calculation)
        sum(
            case 
                when transaction_type = 'BUY' 
                then quantity * price_per_unit
                else 0
            end
        ) over (
            partition by asset_symbol
            order by transaction_date, transaction_id
            rows between unbounded preceding and current row
        ) as cumulative_investment,
        
        -- Running total of shares purchased (for cost basis denominator)
        sum(
            case 
                when transaction_type = 'BUY' 
                then quantity
                else 0
            end
        ) over (
            partition by asset_symbol
            order by transaction_date, transaction_id
            rows between unbounded preceding and current row
        ) as cumulative_shares_purchased
        
    from transactions
),

-- Calculate cost basis using weighted average
positions_with_cost_basis as (
    select
        transaction_date,
        asset_symbol,
        cumulative_quantity as current_position,
        
        -- Weighted average cost basis
        case
            when cumulative_shares_purchased > 0
            then cumulative_investment / cumulative_shares_purchased
            else null
        end as avg_cost_basis,
        
        cumulative_investment as total_invested,
        
        -- Flag when position is opened or closed
        lag(cumulative_quantity) over (
            partition by asset_symbol
            order by transaction_date
        ) as prev_position,
        
        case
            when lag(cumulative_quantity) over (
                partition by asset_symbol order by transaction_date
            ) = 0 or lag(cumulative_quantity) over (
                partition by asset_symbol order by transaction_date
            ) is null
            then true
            else false
        end as is_position_opened,
        
        case
            when cumulative_quantity = 0
            then true
            else false
        end as is_position_closed
        
    from cumulative_positions
),

-- Get the most recent position for each asset
latest_positions as (
    select
        asset_symbol,
        max(transaction_date) as last_transaction_date,
        
    from positions_with_cost_basis
    group by asset_symbol
),

final as (
    select
        p.asset_symbol,
        p.transaction_date,
        p.current_position,
        p.avg_cost_basis,
        p.total_invested,
        p.is_position_opened,
        p.is_position_closed,
        
        -- Mark if this is the current position
        case
            when p.transaction_date = l.last_transaction_date
            then true
            else false
        end as is_current_position,
        
        -- Calculate days held
        date_diff(
            current_date(),
            p.transaction_date,
            day
        ) as days_held
        
    from positions_with_cost_basis p
    left join latest_positions l
        on p.asset_symbol = l.asset_symbol
)

select * from final
where current_position != 0  -- Only include open positions
