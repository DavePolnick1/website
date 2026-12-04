"""Offline smoke tests for site-monitor parser and GSC export interpretation."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from monitor_public_site import inspect, report
from analyze_gsc_export import aggregate, read_rows, report_text


class SiteMonitorTests(unittest.TestCase):
    def test_html_signals(self):
        page = b'<html><head><title>Houston real estate</title><meta name="description" content="Useful page"><link rel="canonical" href="https://davidpolnick.com/houston-guides/"></head></html>'
        signals, warnings = inspect("/houston-guides/", page, "text/html")
        self.assertFalse(warnings)
        self.assertEqual(signals["title"], "Houston real estate")

    def test_wrong_canonical_detected(self):
        signals, warnings = inspect("/", b'<title>Home</title><meta name="description" content="ok"><link rel="canonical" href="https://example.com/">', "text/html")
        self.assertIn("Missing/unexpected canonical", warnings)

    def test_sitemap_requires_hub(self):
        xml = b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://davidpolnick.com/</loc></url></urlset>'
        _, warnings = inspect("/sitemap.xml", xml, "application/xml")
        self.assertIn("Sitemap missing Houston guide hub", warnings)

    def test_status_aggregates(self):
        self.assertFalse(report([{"issues": []}, {"issues": ["timeout"]}])["ok"])


class GSCTests(unittest.TestCase):
    def test_csv_rows(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "Queries.csv"
            with path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Top queries", "Clicks", "Impressions", "CTR", "Position"])
                writer.writerow(["houston realtor", "2", "120", "1.67%", "8.3"])
                writer.writerow(["david polnick", "4", "40", "10%", "1.2"])
            # GSC sometimes exports "Top queries", not "Query".
            with self.assertRaises(ValueError):
                read_rows(path)
            path.write_text("Query,Clicks,Impressions,CTR,Position\nhouston realtor,2,120,1.67%,8.3\ndavid polnick,4,40,10%,1.2\n")
            rows = read_rows(path)
            self.assertEqual(len(rows), 2)
            self.assertTrue(rows[1]["brand"])
            a = aggregate(rows)
            self.assertEqual(a["impressions"], 160)
            self.assertIn("Non-branded", report_text(rows))


if __name__ == "__main__":
    unittest.main()
