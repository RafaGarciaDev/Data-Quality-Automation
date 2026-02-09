{{
    config(
        materialized='view',
        tags=['marts', 'metrics', 'kpi']
    )
}}

with current_positions as (
    select * from {{ ref('int_portfolio_positions') }}
    where is_current_position = true
),

current_prices as (
    select
        stock_symbol,
        close_price as current_price,
        trading_date as price_date
    from {{ ref('stg_stock_prices') }}
    qualify row_number() over (partition by stock_symbol order by trading_date desc) = 1
),

position_values as (
    select
        p.asset_symbol,
        p.current_position,
        p.avg_cost_basis,
        p.total_invested,
        pr.current_price,
        
        -- Calculate current market value
        p.current_position * pr.current_price as current_market_value,
        
        -- Calculate unrealized gain/loss
        (p.current_position * pr.current_price) - p.total_invested as unrealized_gain_loss,
        
        -- Calculate return percentage
        case
            when p.total_invested > 0
            then ((p.current_position * pr.current_price) - p.total_invested) / p.total_invested * 100
            else null
        end as return_pct
        
    from current_positions p
    left join current_prices pr
        on p.asset_symbol = pr.stock_symbol
),

-- Calculate portfolio-level metrics
portfolio_totals as (
    select
        sum(total_invested) as total_portfolio_invested,
        sum(current_market_value) as total_portfolio_value,
        sum(unrealized_gain_loss) as total_unrealized_gain_loss,
        
        case
            when sum(total_invested) > 0
            then (sum(current_market_value) - sum(total_invested)) / sum(total_invested) * 100
            else null
        end as portfolio_return_pct,
        
        count(distinct asset_symbol) as number_of_positions
        
    from position_values
),

-- Calculate position weights
position_weights as (
    select
        pv.*,
        pt.total_portfolio_value,
        
        case
            when pt.total_portfolio_value > 0
            then pv.current_market_value / pt.total_portfolio_value * 100
            else 0
        end as portfolio_weight_pct
        
    from position_values pv
    cross join portfolio_totals pt
),

-- Get historical returns for Sharpe Ratio calculation
returns_data as (
    select
        stock_symbol,
        avg(simple_return) as avg_daily_return,
        stddev(simple_return) as daily_volatility
    from {{ ref('int_daily_returns') }}
    where trading_date >= date_sub(current_date(), interval 1 year)
    group by stock_symbol
),

-- Calculate risk metrics
risk_metrics as (
    select
        pw.*,
        r.avg_daily_return,
        r.daily_volatility,
        
        -- Annualize metrics
        r.avg_daily_return * {{ var('trading_days_per_year') }} as annualized_return,
        r.daily_volatility * sqrt({{ var('trading_days_per_year') }}) as annualized_volatility,
        
        -- Sharpe Ratio
        case
            when r.daily_volatility > 0
            then (
                (r.avg_daily_return * {{ var('trading_days_per_year') }}) - {{ var('risk_free_rate') }}
            ) / (r.daily_volatility * sqrt({{ var('trading_days_per_year') }))
            else null
        end as sharpe_ratio
        
    from position_weights pw
    left join returns_data r
        on pw.asset_symbol = r.stock_symbol
),

final as (
    select
        -- Asset information
        asset_symbol,
        
        -- Position details
        current_position,
        avg_cost_basis,
        current_price,
        
        -- Values
        total_invested,
        current_market_value,
        unrealized_gain_loss,
        return_pct,
        
        -- Portfolio allocation
        portfolio_weight_pct,
        total_portfolio_value,
        
        -- Risk metrics
        annualized_return,
        annualized_volatility,
        sharpe_ratio,
        
        -- As of date
        current_date() as as_of_date,
        current_timestamp() as dbt_loaded_at
        
    from risk_metrics
)

select * from final
order by current_market_value desc
