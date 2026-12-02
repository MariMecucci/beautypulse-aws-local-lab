# Architecture decisions

- Bronze preserves source order and invalid records. Silver validates types, date, categories, positive quantity, nonnegative integer cents and first-valid-order deduplication. Quarantine retains reasons.
- Gold aggregates revenue, units and order counts by date and category.
- Each sample represents one order line; multi-line order modeling and relational dimensions are future work.
- Content-derived ID makes same-input output repeatable. S3 keys and DynamoDB metadata use this ID. Multi-object writes are not atomic: SUCCESS metadata is written only after uploads. A retry can overwrite the same keys. Concurrent writers and transactional guarantees are out of scope.
- All AWS operations are directed at an explicit TLS loopback endpoint using emulator-generated credentials and its CA. STS is checked before publishing. No production credentials, deployment or real business data.
- Offline tests cover transforms and endpoint validation, not emulator fidelity.
