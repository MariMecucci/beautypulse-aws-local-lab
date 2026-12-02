import io
import unittest
from unittest.mock import Mock
from beautypulse.pipeline import encode, sample_orders, transform
from beautypulse.verify import verify_artifacts

class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.artifacts = transform(sample_orders())
        m = self.artifacts["manifest.json"]
        self.prefix = f"runs/{m['run_id']}/"
        self.s3, self.ddb, self.sts = Mock(), Mock(), Mock()
        self.sts.get_caller_identity.return_value = {"Account": "000000000000"}
        self.s3.get_paginator.return_value.paginate.return_value = [
            {"Contents": [{"Key": self.prefix + name} for name in self.artifacts]}]
        self.s3.get_object.side_effect = lambda **kw: {
            "Body": io.BytesIO(encode(self.artifacts[kw["Key"][len(self.prefix):]]))}
        self.ddb.get_item.return_value = {"Item": {
            "run_id": {"S": m["run_id"]}, "status": {"S": "SUCCESS"},
            **{k: {"N": str(m[k])} for k in
               ("input_count", "accepted_count", "rejected_count", "revenue_cents")}}}

    def verify(self):
        return verify_artifacts(self.artifacts, self.s3, self.ddb, self.sts)

    def test_verifies_all_objects_and_metadata(self):
        self.assertEqual(self.verify()["objects_verified"], 5)

    def test_rejects_non_emulator_account_before_reads(self):
        self.sts.get_caller_identity.return_value = {"Account": "123456789012"}
        with self.assertRaises(RuntimeError):
            self.verify()
        self.s3.get_paginator.assert_not_called()

    def test_rejects_missing_objects(self):
        self.s3.get_paginator.return_value.paginate.return_value = [{}]
        with self.assertRaises(ValueError):
            self.verify()

    def test_rejects_modified_payload(self):
        self.s3.get_object.side_effect = lambda **kw: {"Body": io.BytesIO(b"corrupt")}
        with self.assertRaises(ValueError):
            self.verify()

    def test_rejects_missing_metadata(self):
        self.ddb.get_item.return_value = {}
        with self.assertRaises(ValueError):
            self.verify()
