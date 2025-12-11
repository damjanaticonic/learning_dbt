{{ config(materialized='table') }}
select
    id as customer_id,
    first_name,
    last_name,
    email
from `bigquery-public-data.thelook_ecommerce.users`
limit 100