# Online Retail Data Platform

A data pipeline for an online retail company. It extracts data from a transactional PostgreSQL database, loads it into a warehouse, and uses dbt to build a star schema that analysts can query.

## Architecture

```mermaid
flowchart LR
    A[Source DB - Supabase Postgres - schema shop] -->|Python extract and load: full and incremental| B[Warehouse staging schema]
    B -->|dbt staging models| C[stg views]
    C -->|dbt marts| D[Warehouse analytics schema - star schema]
    D --> E[SQL analysis - 5 business questions]
```

The source database is read-only. All writes go to the local warehouse (`retail_dw`).

## Extraction option: Python

I chose Python (pandas, SQLAlchemy, psycopg2) instead of Airbyte.

**Why:** Watermarks, idempotent upserts, chunked reads, retries and logging are behaviours that have to be built in code. Using Python gave me full control over each one and let me see exactly how it works. A tool like Airbyte would have handled most of this through configuration, and I wanted to understand the mechanics first.

## How extract and load works

| Table | Load type | Reason |
|---|---|---|
| categories, products, customers, addresses | Full (truncate and reload) | Small tables |
| orders, order_items, payments | Incremental on `updated_at` | Larger and changing |

- **No duplicates:** every write is an upsert (`INSERT ... ON CONFLICT DO UPDATE`), so re-runs are safe.
- **Watermark:** the newest `updated_at` loaded is saved in `staging.etl_watermark`, in the same transaction as the data, so a failed load saves nothing.
- **Future-dated rows:** the watermark never moves past the moment a run starts. Rows with a later `updated_at` are skipped and logged as a warning.
- **Chunked reads:** rows stream from the source 1,000 at a time.
- **Logging:** every run writes to `logs/pipeline.log` (rows read, rows loaded, time, errors).
- **Retries:** connection failures are retried 3 times with a 5 second wait. Host and user names are hidden in error messages.
- **Failure and recovery:** see `docs/sample_run_log.txt`, which shows a run with a wrong password and the recovery afterwards.

## Warehouse model

**Grain:** `fact_order_items` has one row per order line (one product within one order). `fact_payments` has one row per payment attempt.

**Design decision:** The source data is messy, so staging keeps untouched raw copies and all cleaning happens in the dbt stg_ models.

No foreign keys in staging: Staging is a raw copy of the source, which has missing emails, duplicates and invalid quantities. Enforcing constraints there would let one bad row fail the whole load. Constraints are enforced later in the dbt tests, where problems surface as warnings I can read.

Status clean-up lives in a seed file: The mapping is in order_status_map.csv rather than hard-coded SQL, so a new spelling like Complete is a one-row fix with no model changes.

Full notes are in `docs/warehouse_erd.md`. The ERD:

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

## dbt

- 7 sources, 7 staging models (`stg_*`), 3 dimensions, 2 facts, 1 incremental model (`agg_daily_sales`), 1 seed (`order_status_map`)
- 28 tests: 26 pass, 2 warn by design (15 customers without an email, 10 duplicated emails)
- Lineage graph:

![dbt lineage graph](docs/lineage_graph.png)

## Data quality

Problems found in the source and how each is handled are listed in `docs/data_quality.md`.

## SQL analysis

Five business questions are answered in `sql/analysis_queries.sql`, each with a one-line interpretation. Revenue means order lines whose order is not cancelled, refunded or pending.

## How to run (from a fresh clone)

Requires Python 3.9+, Git, and a local PostgreSQL with a database named `retail_dw`.

```bash
git clone https://github.com/JudgeJoel/retail-data-platform.git
cd retail-data-platform
python -m venv .venv
source .venv/Scripts/activate        # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                 # then fill in your values (never commit .env)

python src/setup_warehouse.py        # creates staging tables
python src/main.py                   # extract and load

cd dbt_project
dotenv -f ../.env run -- dbt seed --profiles-dir .
dotenv -f ../.env run -- dbt run --profiles-dir .
dotenv -f ../.env run -- dbt test --profiles-dir .
cd ..

python src/run_analysis.py           # add a query number, e.g. 2, to see every row
```

## What I would improve

Capture deletes in the incremental tables: orders, order_items and payments load incrementally using updated_at, so a row deleted in the source stays in staging. A periodic full compare or change data capture (CDC) would fix this. The four small tables are truncated and reloaded on every run, so deletes are already picked up there.

Track history with SCD Type 2: The dimensions are rebuilt from staging on each run, so customer city and product price are overwritten (SCD Type 1). Moving to Type 2 would let past orders keep the city and price that applied at the time.
