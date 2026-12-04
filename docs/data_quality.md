# Data Quality Report

Issues found while exploring the source database (schema `shop`).

| # | Issue | Table | Evidence | Planned handling |
|---|-------|-------|----------|------------------|
| 1 | Inconsistent status casing | orders | completed 822, Completed 69, COMPLETE 68 | Standardise with lower/trim and map "complete" to "completed" in stg_orders |
| 2 | Missing email | customers | 15 rows null | Keep the row, mark email as unknown in stg_customers |
| 3 | Missing phone | customers | 12 rows null | Keep the row |
| 4 | Duplicate emails | customers | at least 4 emails appear twice | Investigate whether true duplicate customers; decide in dbt |
| 5 | Invalid quantity | order_items | 5 rows with quantity <= 0 | Flag and exclude from the fact table |
| 6 | Negative total | orders | 1 row | Flag in stg_orders |
| 7 | Future-dated updated_at | order_items | max updated_at is 2026-12-13, after today | Do not use blindly as watermark; investigate |

## Confirmed by dbt tests

- 15 customers have no email (`not_null_stg_customers_email`, severity warn)
- 10 email addresses appear more than once (`unique_stg_customers_email`, severity warn)
- Order status values are standardised: the `accepted_values` test passes after cleaning
- Every fact row points to an existing customer, product and date (`relationships` tests pass)
- No negative `net_amount` in `fact_order_items`
