# BeautyPulse — Fashion, Beauty & K-Culture Commerce Intelligence

## Business context
A fictional omnichannel-inspired retailer sells K-beauty, makeup, fragrance, fashion, albums and fan merchandise. It runs fictional collection launches and K-pop comeback-inspired campaigns. This project builds the data foundation for commercial analytics, not a consumer recommendation system. All companies, artists, customers, campaigns and transactions in the proposed dataset are fictional; no actual commercial results are claimed.

## Business questions
- Revenue, units and distinct orders by category, product, day and channel.
- Sales before, during and after fictional collection launches or comeback-inspired campaigns (descriptive comparison, not causal attribution).
- Average order value = accepted order revenue / distinct accepted orders.
- Product demand by units sold; no inventory availability or margin claims without the relevant data.
- Rejected records, duplicate keys and reconciliation of accepted revenue across layers.

## Proposed data contracts (future work)
| Entity | Grain / key | Selected fields |
| --- | --- | --- |
| products | one per product_id | category, collection_id, fictional brand, list_price_cents |
| customers | one per synthetic customer_id | optional synthetic segment; no personal data |
| orders | one per order_id | order_date, customer_id, channel, currency |
| order_items | one per order_id + line_id | product_id, quantity, unit_price_cents, optional campaign_id |
| campaigns | one per campaign_id | fictional name, campaign_type, start_date, end_date |

Categories: skincare, makeup, fragrance, fashion, albums and merchandise. Keep currency BRL and monetary values in integer cents. For v2, define cancellation/return semantics explicitly before calling revenue net revenue; initial metrics are gross accepted line sales. Campaign participation must be explicit; do not infer attribution merely from dates.

## Proposed layers
- Bronze: immutable source snapshots, ingestion metadata and raw records.
- Silver: contract validation, composite-key deduplication, referential integrity and quarantine with reasons.
- Gold: fact_order_items, product/date/campaign dimensions, daily category and campaign sales. Distinct order counts are non-additive across categories; compute at the requested grain.
- Local S3: artifacts; local DynamoDB: run metadata. SQL and Parquet are planned, not implemented.
- Local API fixture: pagination, retries and schema drift tests before any external integrations.

## Delivery sequence
1. Complete existing Windows AWS Emulator and end-to-end S3/DynamoDB acceptance tests (#1, #2). Keep the current small beauty dataset unchanged for a stable baseline.
2. Expand synthetic domain and data contracts (#3).
3. Implement local API ingestion and data-quality tests (#4).
4. Add SQL/Parquet analytics and reconciliation (#5).
5. Add run observability; assess optional orchestration based on verified emulator compatibility (#6).
6. Publish reproducible technical case study and evidence (#7).

## Cost and scope
No AWS account, credit card, paid cloud resources or production credentials. AWS SDK integration targets the explicit local emulator endpoint only. The lab does not demonstrate live AWS deployment, cloud-scale performance or an AWS certification. Relate the project to data lakehouse learning as complementary practice, not a substitute for official assessment.
