"""Read-back verification for the explicit local AWS Emulator only."""
import json
from beautypulse.aws_local import BUCKET, TABLE, clients
from beautypulse.pipeline import encode, sample_orders, transform

def verify_artifacts(artifacts, s3, ddb, sts):
    if sts.get_caller_identity()["Account"] != "000000000000":
        raise RuntimeError("Unexpected account; verification refused")
    manifest = artifacts["manifest.json"]
    run_id = manifest["run_id"]
    prefix = f"runs/{run_id}/"
    expected = {prefix + name: encode(value) for name, value in artifacts.items()}
    actual = set()
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix):
        actual.update(obj["Key"] for obj in page.get("Contents", []))
    if actual != set(expected):
        raise ValueError("S3 artifact keys differ from expected")
    for key, payload in expected.items():
        stream = s3.get_object(Bucket=BUCKET, Key=key)["Body"]
        try:
            if stream.read() != payload:
                raise ValueError(f"S3 payload mismatch: {key}")
        finally:
            stream.close()
    item = ddb.get_item(TableName=TABLE, Key={"run_id": {"S": run_id}},
                        ConsistentRead=True).get("Item", {})
    fields = ("input_count", "accepted_count", "rejected_count", "revenue_cents")
    expected_item = {"run_id": {"S": run_id}, "status": {"S": "SUCCESS"},
                     **{k: {"N": str(manifest[k])} for k in fields}}
    if any(item.get(k) != v for k, v in expected_item.items()):
        raise ValueError("DynamoDB run metadata mismatch")
    return {"verified": True, "run_id": run_id, "objects_verified": len(expected),
            **{k: manifest[k] for k in fields}}

def main():
    print(json.dumps(verify_artifacts(transform(sample_orders()), *clients()), indent=2))

if __name__ == "__main__":
    main()
