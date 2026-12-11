# Created and owned by Shoukhin.
import unittest
from tool import render, normalize
def row(at=0,d=100000000,u=50000000,**kw):
    return dict(at=at,download_bps=d,upload_bps=u,**kw)
class Tests(unittest.TestCase):
    def test_report(self):
        html=render({"samples":[row()]})
        self.assertIn("<!doctype html>",html)
        self.assertIn("100.00 Mbps",html)
        self.assertIn("50.00 Mbps",html)
        self.assertIn("width:100.000%",html)
        self.assertIn("width:50.000%",html)
    def test_medians(self):
        html=render({"samples":[row(0,10000000,20000000),row(1,30000000,40000000)]})
        self.assertIn("Median download: <strong>20.00 Mbps",html)
        self.assertIn("Median upload: <strong>30.00 Mbps",html)
    def test_optional(self):
        html=render({"samples":[row(latency_ms=12.5,loss_percent=1.5)]})
        self.assertIn("12.50 ms",html);self.assertIn("1.50%",html)
        self.assertIn("Not measured",render({"samples":[row()]}))
    def test_zero(self):
        self.assertIn("width:0.000%",render({"samples":[row(d=0,u=0)]}))
    def test_utc(self):
        self.assertIn("1970-01-01T00:00:00+00:00",render({"samples":[row()]}))
    def test_ignore_untrusted_extra(self):
        html=render({"samples":[row(label="<script>unsafe</script>",url="external.example")]})
        self.assertNotIn("<script",html)
        self.assertNotIn("external.example",html)
    def test_no_external_assets(self):
        html=render({"samples":[row()]})
        self.assertNotIn("http:",html);self.assertNotIn("https:",html)
        self.assertNotIn("<script",html)
    def test_invalid(self):
        for rows in ([],[row(-1)],[row(0,d=True)],[row(0,u=-1)],[row(0),row(0)],[row(latency_ms=float("nan"))],[row(loss_percent=101)],[row(253402300800)]):
            with self.assertRaises(ValueError):normalize({"samples":rows})
    def test_large_timestamp(self):
        self.assertIn("9999-12-31T23:59:59+00:00",render({"samples":[row(253402300799)]}))
