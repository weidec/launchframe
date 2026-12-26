"""Tests for the zero-dependency LaunchFrame audit."""
from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from launch_audit import LaunchAuditor, main  # noqa: E402

PNG_1200 = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 1200, 630) + b"\x08\x02\x00\x00\x00\x00\x00\x00\x00"


def write_site(base: Path) -> None:
    (base / "assets").mkdir()
    (base / "downloads").mkdir()
    (base / "assets" / "og.png").write_bytes(PNG_1200)
    (base / "assets" / "screen.png").write_bytes(b"fake screenshot for audit fixture")
    (base / "assets" / "favicon.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
    (base / "assets" / "app.css").write_text("body { color: #fff; }", encoding="utf-8")
    (base / "downloads" / "app.zip").write_bytes(b"PK\x03\x04 fixture")
    (base / "index.html").write_text(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LaunchFrame demo landing page</title>
<meta name="description" content="LaunchFrame turns a real working project into a clear, honest and launch-ready website that you can verify before publishing.">
<meta property="og:title" content="LaunchFrame demo">
<meta property="og:description" content="A real landing page fixture for the LaunchFrame audit.">
<meta property="og:image" content="assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg">
<link rel="stylesheet" href="assets/app.css">
</head>
<body>
<main>
<h1>Ship something real</h1>
<a href="#features">Learn more about the features</a>
<section id="features">
<img src="assets/screen.png" width="1200" height="630" alt="Real screenshot of the product interface">
<a href="downloads/app.zip">Download the app</a>
</section>
</main>
</body>
</html>
""",
        encoding="utf-8",
    )


class LaunchAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="launchframe-test-")
        self.site = Path(self.tmp.name) / "site"
        self.site.mkdir()
        write_site(self.site)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def rules(self, findings, level=None):
        return {f.rule for f in findings if level is None or f.level == level}

    def test_good_fixture_passes(self):
        result = LaunchAuditor(self.site).run()
        fails = [f for f in result if f.level == "fail"]
        warns = [f for f in result if f.level == "warn"]
        self.assertEqual([], fails, fails)
        self.assertEqual([], warns, warns)

    def test_placeholders_and_missing_accessibility_are_caught(self):
        path = self.site / "index.html"
        html = path.read_text(encoding="utf-8")
        html = html.replace("LaunchFrame demo landing page", "My Site")
        html = html.replace('<img src="assets/screen.png" width="1200" height="630" alt="Real screenshot of the product interface">', '<img src="assets/screen.png">')
        html = html.replace("Ship something real", "Lorem ipsum dolor")
        path.write_text(html, encoding="utf-8")
        findings = LaunchAuditor(self.site).run()
        rules = self.rules(findings, "fail")
        self.assertIn("title", rules)
        self.assertIn("img-alt", rules)
        self.assertIn("placeholder-copy", rules)

    def test_missing_local_asset_and_broken_anchor_fail(self):
        (self.site / "downloads" / "app.zip").unlink()
        path = self.site / "index.html"
        path.write_text(path.read_text(encoding="utf-8").replace('<a href="#features">', '<a href="#missing-anchor">'), encoding="utf-8")
        findings = LaunchAuditor(self.site).run()
        rules = self.rules(findings, "fail")
        self.assertIn("link", rules)
        self.assertIn("anchor-target", rules)

    def test_missing_og_image_and_viewport_are_caught(self):
        path = self.site / "index.html"
        html = path.read_text(encoding="utf-8")
        html = html.replace('<meta name="viewport" content="width=device-width, initial-scale=1">', "")
        html = html.replace('<meta property="og:image" content="assets/og.png">', '<meta property="og:image" content="assets/missing-og.png">')
        path.write_text(html, encoding="utf-8")
        findings = LaunchAuditor(self.site).run()
        rules = self.rules(findings, "fail")
        self.assertIn("viewport", rules)
        self.assertIn("og-image", rules)

    def test_missing_entry_is_reported_not_raised(self):
        findings = LaunchAuditor(Path(self.tmp.name) / "nope").run()
        self.assertEqual(["fail"], [f.level for f in findings])
        self.assertEqual("target", findings[0].rule)

    def test_cli_json_output_and_exit_code(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "launch_audit.py"), str(self.site), "--json"],
            capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertEqual(0, proc.returncode, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(0, data["summary"]["fail"])
        self.assertEqual("0.1.0", data["version"])
        self.assertGreaterEqual(data["summary"]["pass"], 8)

    def test_strict_mode_turns_warning_into_failure(self):
        path = self.site / "index.html"
        html = path.read_text(encoding="utf-8").replace("</main>", "<a href='#'>placeholder action</a></main>")
        path.write_text(html, encoding="utf-8")
        with redirect_stdout(StringIO()):
            rc = main([str(self.site), "--strict", "--json"])
        self.assertEqual(1, rc)


if __name__ == "__main__":
    unittest.main()
