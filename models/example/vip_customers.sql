select
    *
from {{ ref('customers_test') }}
where customer_id < 50