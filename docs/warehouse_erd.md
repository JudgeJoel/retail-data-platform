# Warehouse Model (Star Schema)

## Grain

`fact_order_items`: one row per order line (one product within one order).
`fact_payments`: one row per payment attempt for an order.

## Design decisions

- `categories` is folded into `dim_product`, and each customer's default address is folded into `dim_customer`. Analysts join fewer tables.
- Dimensions use surrogate keys. The source IDs are kept as natural keys for traceability.
- Customer city and product price change over time. This version overwrites them (SCD Type 1). SCD Type 2 is a possible extension.

```mermaid
erDiagram
    dim_customer ||--o{ fact_order_items : "buys"
    dim_product ||--o{ fact_order_items : "sold in"
    dim_date ||--o{ fact_order_items : "ordered on"
    dim_customer ||--o{ fact_payments : "pays"
    dim_date ||--o{ fact_payments : "paid on"

    dim_customer {
        bigint customer_key PK
        bigint customer_id
        text full_name
        text email
        text phone
        date signup_date
        boolean is_active
        text city
        text state
    }

    dim_product {
        bigint product_key PK
        bigint product_id
        text sku
        text product_name
        text category_name
        numeric unit_price
        numeric cost_price
        boolean is_active
    }

    dim_date {
        int date_key PK
        date full_date
        int year
        int quarter
        int month
        text month_name
        int day_of_week
        boolean is_weekend
    }

    fact_order_items {
        bigint order_item_id
        bigint order_id
        bigint customer_key FK
        bigint product_key FK
        int order_date_key FK
        text order_status
        int quantity
        numeric unit_price
        numeric discount_pct
        numeric net_amount
    }

    fact_payments {
        bigint payment_id
        bigint order_id
        bigint customer_key FK
        int paid_date_key FK
        text payment_method
        text payment_status
        numeric amount
    }
```
