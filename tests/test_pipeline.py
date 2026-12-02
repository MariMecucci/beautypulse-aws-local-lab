import unittest
from beautypulse.pipeline import sample_orders, transform
from beautypulse.aws_local import validate_endpoint, ENDPOINT

class PipelineTests(unittest.TestCase):
    def test_reconciliation(self):
        a = transform(sample_orders())
        m = a["manifest.json"]
        self.assertEqual(m["input_count"], m["accepted_count"] + m["rejected_count"])
        self.assertEqual(m["accepted_count"], 4)
        self.assertEqual(m["rejected_count"], 2)

    def test_revenue(self):
        a = transform(sample_orders())
        self.assertEqual(a["manifest.json"]["revenue_cents"], 42930)
        self.assertEqual(sum(r["revenue_cents"] for r in a["gold/daily_category_sales.json"]), 42930)

    def test_idempotent(self):
        self.assertEqual(transform(sample_orders()), transform(sample_orders()))

    def test_quarantine(self):
        a = transform(sample_orders())
        self.assertEqual([r["reason"] for r in a["quarantine/rejected.json"]], ["duplicate_order_id", "invalid_quantity"])

    def test_empty(self):
        self.assertEqual(transform([])["manifest.json"]["input_count"], 0)

    def test_local_endpoint_only(self):
        self.assertEqual(validate_endpoint(ENDPOINT), ENDPOINT)
        for value in (None, "https://s3.amazonaws.com", "http://127.0.0.1:9297", "https://localhost:9297"):
            with self.assertRaises(ValueError):
                validate_endpoint(value)
