# BeautyPulse AWS Local Lab

Local-first cloud data engineering project for a fictional beauty retailer, with a planned expansion into fashion and K-culture commerce. Built to demonstrate reproducible ingestion, data quality, Medallion architecture and AWS SDK integration without deploying paid cloud resources.

**Status:** runnable offline pipeline; AWS Emulator integration included but pending end-to-end validation.

## Architecture
```mermaid
flowchart LR
  A[Synthetic orders] --> B[Bronze JSON]
  B --> C[Silver validated orders]
  C --> D[Gold daily category sales]
  C --> Q[Rejected records]
  B --> S[Local S3 emulator]
  C --> S
  D --> S
  Q --> S
  D --> M[DynamoDB run metadata]
```

The same Python transformation runs offline or with the official AWS Emulator. The latter uploads artifacts to local S3 and records run metadata in local DynamoDB. This is not a live AWS deployment or a claim of cloud production equivalence.

## Run offline
Requires Python 3.11+. From the repository root:
```sh
python -m unittest discover -s tests -v
python -m beautypulse.pipeline --output artifacts
```
Input is synthetic and deterministic. Repeated inputs produce the same content-derived run ID. Revenue is represented in integer BRL cents. Output includes Bronze, Silver, Gold, quarantine and manifest JSON. No credentials or cloud requests are needed.

## Run with AWS Emulator
See [Windows setup](docs/emulator.md). Install boto3 using `python -m pip install -r requirements.txt`. Only the explicit HTTPS loopback endpoint and emulator-generated credentials are accepted. Keep Docker ports bound to loopback. No real AWS credentials are needed.

After publishing, run `python -m beautypulse.verify` to verify S3 artifacts and DynamoDB metadata; repeat the publish/verify cycle to check stable keys. See the Windows guide for the full acceptance test. This verification code has offline mock tests; emulator execution remains pending.

## Documentation
- [Fashion, beauty and K-culture business scope](docs/commerce-domain.md)
- [Architecture and decisions](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [AWS Emulator setup](docs/emulator.md)

## Scope and limitations
Synthetic data only. The emulator is for development/testing, not production or security assurance. Its resources are ephemeral. Glue, Athena, Lambda, SQS, Terraform and cloud deployments are not implemented. No claimed production scale, cost savings or real customer data.
