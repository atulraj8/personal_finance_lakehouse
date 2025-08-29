{{
  config(
    materialized='table'
  )
}}

select
    date_trunc('month', transaction_dttm)::date as spend_month,
    category,
    sum(amount) as total_spend
from {{ ref('transactions') }} -- Reads from your new Silver table
group by 1, 2
order by 1 desc, 3 desc