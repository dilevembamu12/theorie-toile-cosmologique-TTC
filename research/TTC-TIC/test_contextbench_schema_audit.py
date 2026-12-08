import unittest
import pyarrow as pa
from contextbench_inventory import FIELDS
from contextbench_schema_audit import describe
class SchemaAudit(unittest.TestCase):
    def test_restricted_default(self):
        s=pa.schema([(f,pa.string()) for f in FIELDS]+[("unknown_annotation",pa.string())])
        r=describe(s)
        self.assertEqual(r[-1]["classification"],"restricted_pending_review")
        self.assertEqual(sum(x["classification"]=="approved_inventory_metadata" for x in r),6)
    def test_missing_fields(self):
        with self.assertRaises(ValueError):describe(pa.schema([("instance_id",pa.string())]))
    def test_duplicates(self):
        with self.assertRaises(ValueError):describe(pa.schema([(f,pa.string()) for f in FIELDS]+[("repo",pa.string())]))
    def test_invalid_name(self):
        with self.assertRaises(ValueError):describe(pa.schema([(f,pa.string()) for f in FIELDS]+[("bad field",pa.string())]))
