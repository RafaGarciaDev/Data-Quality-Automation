{{
    config(
        materialized='ephemeral',
        tags=['intermediate', 'returns']
    )
}}

with stock_prices as (
    select * from {{ ref('stg_stock_prices') }}
),

price_with_lag as (
    select
        stock_symbol,
        trading_date,
        close_price,
        
        -- Get previous day's close price
        lag(close_price) over (
            partition by stock_symbol 
            order by trading_date
        ) as prev_close_price,
        
        -- Get trading date from previous record
        lag(trading_date) over (
            partition by stock_symbol 
            order by trading_date
        ) as prev_trading_date
        
    from stock_prices
),

returns_calculated as (
    select
        stock_symbol,
        trading_date,
        close_price,
        prev_close_price,
        
        -- Simple return
        case
            when prev_close_price is not null and prev_close_price > 0
            then (close_price - prev_close_price) / prev_close_price
            else null
        end as simple_return,
        
        -- Log return (more appropriate for aggregation)
        case
            when prev_close_price is not null and prev_close_price > 0 and close_price > 0
            then ln(close_price / prev_close_price)
            else null
        end as log_return,
        
        -- Check if dates are consecutive trading days
        case
            when prev_trading_date is not null
            then date_diff(trading_date, prev_trading_date, day)
            else null
        end as days_since_prev_trade
        
    from price_with_lag
),

final as (
    select
        stock_symbol,
        trading_date,
        close_price,
        prev_close_price,
        simple_return,
        log_return,
        
        -- Flag non-consecutive trading days (weekends, holidays)
        case
            when days_since_prev_trade is null then null
            when days_since_prev_trade > 3 then true
            else false
        end as has_trading_gap,
        
        -- Annualized volatility (rolling 30-day window)
        stddev(simple_return) over (
            partition by stock_symbol
            order by trading_date
            rows between 29 preceding and current row
        ) * sqrt({{ var('trading_days_per_year') }}) as rolling_30d_volatility,
        
        -- Rolling averages
        avg(simple_return) over (
            partition by stock_symbol
            order by trading_date
            rows between 29 preceding and current row
        ) as rolling_30d_avg_return,
        
        avg(simple_return) over (
            partition by stock_symbol
            order by trading_date
            rows between 89 preceding and current row
        ) as rolling_90d_avg_return
        
    from returns_calculated
)

select * from final
where simple_return is not null  -- Filter out first record for each symbol
