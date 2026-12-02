"""Deterministic offline Medallion pipeline (synthetic BRL orders)."""
import argparse
import hashlib
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

CATEGORIES = {"skincare", "makeup", "fragrance"}

def sample_orders():
    return [
        {"order_id": "BP001", "date": "2026-11-01", "category": "skincare", "quantity": 2, "unit_price_cents": 4990},
        {"order_id": "BP002", "date": "2026-11-01", "category": "makeup", "quantity": 1, "unit_price_cents": 7990},
        {"order_id": "BP003", "date": "2026-11-02", "category": "fragrance", "quantity": 1, "unit_price_cents": 15990},
        {"order_id": "BP004", "date": "2026-11-02", "category": "skincare", "quantity": 3, "unit_price_cents": 2990},
        {"order_id": "BP004", "date": "2026-11-02", "category": "skincare", "quantity": 3, "unit_price_cents": 2990},
        {"order_id": "BP005", "date": "2026-11-02", "category": "makeup", "quantity": -1, "unit_price_cents": 3990},
    ]

def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

def reason(row):
    if not isinstance(row, dict):
        return "invalid_record"
    if not isinstance(row.get("order_id"), str) or not row["order_id"].strip():
        return "missing_order_id"
    try:
        if date.fromisoformat(row["date"]).isoformat() != row["date"]:
            return "invalid_date"
    except (KeyError, TypeError, ValueError):
        return "invalid_date"
    if not isinstance(row.get("category"), str) or row["category"] not in CATEGORIES:
        return "invalid_category"
    if type(row.get("quantity")) is not int or row["quantity"] <= 0:
        return "invalid_quantity"
    if type(row.get("unit_price_cents")) is not int or row["unit_price_cents"] < 0:
        return "invalid_price"
    return None

def transform(rows):
    run_id = hashlib.sha256(encode({"schema": 1, "rows": rows})).hexdigest()
    silver, rejected, seen = [], [], set()
    totals = defaultdict(lambda: {"orders": 0, "units": 0, "revenue_cents": 0})
    for row in rows:
        error = reason(row)
        if not error and row["order_id"] in seen:
            error = "duplicate_order_id"
        if error:
            rejected.append({"reason": error, "record": row})
            continue
        seen.add(row["order_id"])
        clean = {k: row[k] for k in ("order_id", "date", "category", "quantity", "unit_price_cents")}
        clean["revenue_cents"] = clean["quantity"] * clean["unit_price_cents"]
        silver.append(clean)
        group = totals[(clean["date"], clean["category"])]
        group["orders"] += 1
        group["units"] += clean["quantity"]
        group["revenue_cents"] += clean["revenue_cents"]
    gold = [{"date": day, "category": category, **values} for (day, category), values in sorted(totals.items())]
    manifest = {"run_id": run_id, "schema_version": 1, "input_count": len(rows), "accepted_count": len(silver),
                "rejected_count": len(rejected), "revenue_cents": sum(r["revenue_cents"] for r in silver), "currency": "BRL"}
    return {"bronze/orders.json": rows, "silver/orders.json": silver, "gold/daily_category_sales.json": gold,
            "quarantine/rejected.json": rejected, "manifest.json": manifest}

def write_artifacts(artifacts, output):
    root = Path(output)
    for name, value in artifacts.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encode(value) + b"\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="artifacts")
    parser.add_argument("--emulator", action="store_true", help="Also publish to the local AWS Emulator")
    args = parser.parse_args()
    artifacts = transform(sample_orders())
    write_artifacts(artifacts, args.output)
    if args.emulator:
        from beautypulse.aws_local import publish
        publish(artifacts)
    print(json.dumps(artifacts["manifest.json"], indent=2))

if __name__ == "__main__":
    main()
