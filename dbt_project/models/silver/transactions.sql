{{
  config(
    materialized='table'
  )
}}

with source_data as (
    -- Use the source macro to reference external tables
    select * from stg_sms_transactions
)
--['transaction_dttm', 'merchant', 'amount', 'body','bank','status','payment_source','payment_number']
select
    -- Create a unique ID for each transaction
    md5(cast(transaction_dttm as varchar) || '-' || cast(description as varchar) || '-' || cast(amount as varchar)) as transaction_id,
    
    transaction_dttm,
    amount,
    
    -- Use coalesce to handle cases where regex failed to find a merchant
    coalesce(merchant, 'Unknown Merchant') as merchant_name,
    
    -- Add categorization logic based on merchant name
    case
        when lower(merchant) like '%zomato%' then 'Food & Dining'
        when lower(merchant) like '%uber%' then 'Transport'
        when lower(merchant) like '%hdfc%' then 'Banking'
        when lower(merchant) like '%sbi%' then 'Banking'
        when lower(merchant) like '%paytm%' then 'Payment'
        when lower(merchant) like '%phonepe%' then 'Payment'
        else 'Miscellaneous'
    end as category,
    
    description,
    bank_name,
    status,
    payment_source,
    'SMS' as source_type, -- Add metadata about the source
    CURRENT_TIMESTAMP as load_dttm

from source_data