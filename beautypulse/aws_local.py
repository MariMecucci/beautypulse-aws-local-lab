"""Explicit local-only AWS Emulator adapter. No default AWS credential discovery."""
import configparser
import os
from pathlib import Path
from beautypulse.pipeline import encode

ENDPOINT = "https://127.0.0.1:9297"
BUCKET = "beautypulse-local-data"
TABLE = "beautypulse-pipeline-runs"

def validate_endpoint(value):
    if value != ENDPOINT:
        raise ValueError("Only the explicit HTTPS loopback emulator endpoint is allowed")
    return value

def clients():
    endpoint = validate_endpoint(os.environ.get("AWS_ENDPOINT_URL"))
    root = Path.home() / ".aws" / "emulator" / "9297"
    ca = root / "ca.pem"
    credentials = root / "emulator_credentials"
    config = configparser.ConfigParser(interpolation=None)
    if not ca.is_file() or not config.read(credentials):
        raise RuntimeError("Start the local AWS Emulator first")
    section = config["default"]
    import boto3
    from botocore.config import Config
    session = boto3.Session(aws_access_key_id=section["aws_access_key_id"],
                            aws_secret_access_key=section["aws_secret_access_key"],
                            aws_session_token=section.get("aws_session_token"),
                            region_name="us-east-1")
    options = {"endpoint_url": endpoint, "verify": str(ca),
               "config": Config(s3={"addressing_style": "path"}, inject_host_prefix=False, proxies={},
                                connect_timeout=5, read_timeout=30, retries={"max_attempts": 2})}
    return session.client("s3", **options), session.client("dynamodb", **options), session.client("sts", **options)

def publish(artifacts):
    s3, ddb, sts = clients()
    if sts.get_caller_identity()["Account"] != "000000000000":
        raise RuntimeError("Unexpected emulator account; refusing to publish")
    from botocore.exceptions import ClientError
    if BUCKET not in {b["Name"] for b in s3.list_buckets()["Buckets"]}:
        s3.create_bucket(Bucket=BUCKET)
    try:
        ddb.describe_table(TableName=TABLE)
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ResourceNotFoundException":
            raise
        ddb.create_table(TableName=TABLE, KeySchema=[{"AttributeName": "run_id", "KeyType": "HASH"}],
                         AttributeDefinitions=[{"AttributeName": "run_id", "AttributeType": "S"}],
                         BillingMode="PAY_PER_REQUEST")
    ddb.get_waiter("table_exists").wait(TableName=TABLE)
    manifest = artifacts["manifest.json"]
    run_id = manifest["run_id"]
    for name, value in artifacts.items():
        s3.put_object(Bucket=BUCKET, Key=f"runs/{run_id}/{name}", Body=encode(value), ContentType="application/json")
    ddb.put_item(TableName=TABLE, Item={"run_id": {"S": run_id}, "status": {"S": "SUCCESS"},
        **{key: {"N": str(manifest[key])} for key in ("input_count", "accepted_count", "rejected_count", "revenue_cents")}})
    print(f"Published {len(artifacts)} artifacts to local S3 and run metadata to local DynamoDB")
