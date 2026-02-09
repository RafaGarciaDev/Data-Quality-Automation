{% macro calculate_cagr(ending_value, beginning_value, years) %}
    /*
    Calculate Compound Annual Growth Rate (CAGR)
    
    Args:
        ending_value: Final portfolio value
        beginning_value: Initial portfolio value
        years: Number of years
    
    Returns:
        CAGR as a decimal (multiply by 100 for percentage)
    */
    
    case
        when {{ beginning_value }} > 0 and {{ years }} > 0
        then power({{ ending_value }} / {{ beginning_value }}, 1.0 / {{ years }}) - 1
        else null
    end

{% endmacro %}


{% macro calculate_max_drawdown(price_column, partition_by, order_by) %}
    /*
    Calculate Maximum Drawdown for a given price series
    
    Args:
        price_column: Column containing prices
        partition_by: Column to partition by (e.g., stock_symbol)
        order_by: Column to order by (e.g., trading_date)
    
    Returns:
        Maximum drawdown as a decimal (negative value)
    */
    
    with running_max as (
        select
            *,
            max({{ price_column }}) over (
                partition by {{ partition_by }}
                order by {{ order_by }}
                rows between unbounded preceding and current row
            ) as cumulative_max_price
    ),
    
    drawdown_calc as (
        select
            *,
            ({{ price_column }} - cumulative_max_price) / cumulative_max_price as drawdown
    )
    
    select min(drawdown)
    from drawdown_calc

{% endmacro %}


{% macro calculate_sortino_ratio(returns_column, risk_free_rate, partition_by=none) %}
    /*
    Calculate Sortino Ratio (similar to Sharpe but only penalizes downside volatility)
    
    Args:
        returns_column: Column containing returns
        risk_free_rate: Risk-free rate (annual)
        partition_by: Optional partition column
    
    Returns:
        Sortino ratio
    */
    
    {% if partition_by %}
        {% set partition_clause = "partition by " ~ partition_by %}
    {% else %}
        {% set partition_clause = "" %}
    {% endif %}
    
    with downside_returns as (
        select
            {{ partition_by }},
            case
                when {{ returns_column }} < 0
                then {{ returns_column }}
                else 0
            end as downside_return
    ),
    
    metrics as (
        select
            {{ partition_by }},
            avg({{ returns_column }}) * 252 as annualized_return,
            stddev(downside_return) * sqrt(252) as downside_deviation
    )
    
    select
        case
            when downside_deviation > 0
            then (annualized_return - {{ risk_free_rate }}) / downside_deviation
            else null
        end as sortino_ratio
    from metrics

{% endmacro %}


{% macro get_trading_days_between(start_date, end_date) %}
    /*
    Calculate number of trading days between two dates
    Approximation: assumes 252 trading days per year
    
    Args:
        start_date: Start date
        end_date: End date
    
    Returns:
        Approximate number of trading days
    */
    
    round(
        date_diff({{ end_date }}, {{ start_date }}, day) * (252.0 / 365.0)
    )

{% endmacro %}


{% macro pivot_asset_returns(ref_model, asset_column, date_column, return_column) %}
    /*
    Pivot returns by asset to create a correlation matrix
    
    Args:
        ref_model: Model reference containing returns data
        asset_column: Column name for asset identifier
        date_column: Column name for date
        return_column: Column name for returns
    
    Returns:
        Wide-format table with returns by asset
    */
    
    {{ dbt_utils.pivot(
        column=asset_column,
        values=dbt_utils.get_column_values(ref(ref_model), asset_column),
        agg='max',
        then_value=return_column,
        else_value=0,
        alias=True,
        prefix='ret_'
    ) }}

{% endmacro %}
