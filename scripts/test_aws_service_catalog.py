#!/usr/bin/env python3
"""Offline JSON rendering and small, synthetic HTML parser regressions."""
from copy import deepcopy
from datetime import date, datetime
from html import escape
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refresh_aws_service_catalog as ref

FIXTURES = Path(__file__).parent / "fixtures/aws-service-catalog"


def snapshot():
    return json.loads(ref.SOURCE_PATH.read_text(encoding="utf-8"))


class RenderingTest(unittest.TestCase):
    def test_saved_json_reproduces_all_generated_bytes_without_network(self):
        state = snapshot()
        original = deepcopy(state)
        with patch.object(ref, "get", side_effect=AssertionError("network")), patch.object(
                ref, "parse_html", side_effect=AssertionError("HTML parser")):
            outputs = ref.render(state)
        ref.apply_outputs(outputs, check=True)
        self.assertEqual(state, original)
        self.assertEqual(len(outputs), 6)  # Four complete ledgers, two README metadata updates.

    def test_rendering_ignores_wall_clock_and_keeps_sunset_classification(self):
        class FutureDate(date):
            @classmethod
            def today(cls):
                return cls(2099, 1, 1)

        class FutureDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2099, 1, 1, tzinfo=tz)

        expected = ref.render(snapshot())
        with patch.object(ref, "date", FutureDate), patch.object(ref, "datetime", FutureDatetime):
            self.assertEqual(ref.render(snapshot()), expected)
        row = {"stage": "sunset", "end_of_support": "2027-03-31"}
        self.assertEqual(ref.date_state(row, date(2027, 3, 30)), ref.LIFECYCLE_LABELS["sunset"])
        self.assertEqual(ref.date_state(row, date(2027, 3, 31)), ref.EXPIRED_SUNSET_LABEL)

    def test_check_detects_prose_tampering_without_rewriting(self):
        with TemporaryDirectory() as temporary:
            outputs = {Path(temporary) / p.name: text for p, text in ref.render(snapshot()).items()
                       if p.name != "README.md"}
            ref.apply_outputs(outputs)
            target = Path(temporary) / "catalog.md"
            target.write_bytes(target.read_bytes() + b"\nmanual edit\n")
            before = {p: p.read_bytes() for p in outputs}
            with self.assertRaisesRegex(ValueError, "catalog.md"):
                ref.apply_outputs(outputs, check=True)
            self.assertEqual(before, {p: p.read_bytes() for p in outputs})

    def test_check_cli_needs_no_site_packages(self):
        env = dict(os.environ, PYTHONPATH="")
        subprocess.run([sys.executable, "-S", str(Path(ref.__file__)), "--check"],
                       check=True, capture_output=True, env=env)

    def test_rejects_partial_duplicate_and_invalid_json(self):
        def duplicate_service(s):
            s["services"][1] = deepcopy(s["services"][0])

        def duplicate_lifecycle(s):
            s["lifecycle"]["sunset"][1] = deepcopy(s["lifecycle"]["sunset"][0])

        changes = [
            lambda s: s.update(schema_version=2),
            lambda s: s.update(fetched_on="2026-02-30"),
            lambda s: s["sources"].update(endpoints="https://example.com/"),
            lambda s: s.update(services=s["services"][:5]),
            duplicate_service,
            duplicate_lifecycle,
            lambda s: s["services"].__setitem__(0, None),
            lambda s: s["services"][0].update(url="http://example.com/"),
            lambda s: s["lifecycle"].pop("maintenance"),
            lambda s: s["lifecycle"].update(shutdown=[]),
            lambda s: s["lifecycle"]["sunset"][0].update(end_of_support=None),
        ]
        for index, change in enumerate(changes):
            with self.subTest(case=index):
                state = snapshot()
                change(state)
                with self.assertRaises(ValueError):
                    ref.render(state)

    def test_refresh_does_not_replace_source_when_rendering_fails(self):
        with TemporaryDirectory() as temporary:
            source = Path(temporary) / "source.json"
            source.write_bytes(b"original source")
            with patch.object(sys, "argv", ["refresh", "--refresh", "--source", str(source)]), \
                    patch.object(ref, "collect", return_value=snapshot()), \
                    patch.object(ref, "render", side_effect=ValueError("invalid mapping")), \
                    patch.object(sys, "stderr", new_callable=StringIO) as errors:
                self.assertEqual(ref.main(), 1)
                self.assertIn("invalid mapping", errors.getvalue())
            self.assertEqual(source.read_bytes(), b"original source")


class HtmlParserTest(unittest.TestCase):
    def soup(self, name):
        return ref.parse_html((FIXTURES / (name + ".html")).read_bytes())

    def test_short_fetched_pages_are_rejected_before_parsing(self):
        with patch.object(ref, "urlopen", return_value=BytesIO(b"<h2>Services</h2>")):
            with self.assertRaisesRegex(RuntimeError, "incomplete official source"):
                ref.get(ref.SOURCES["endpoints"], None, "endpoints")

    def test_services_heading_and_relative_links(self):
        rows = ref.catalog_records(self.soup("endpoints"))
        self.assertEqual([name for name, _ in rows],
                         ["Amazon EC2", "Amazon S3", "Lambda", "Amazon RDS", "IAM"])
        self.assertEqual(rows[0][1], ref.BASE + "ec2-service.html")
        with self.assertRaisesRegex(RuntimeError, "Services heading"):
            ref.catalog_records(ref.parse_html("<h2>Changed heading</h2>"))

    def test_three_lifecycle_layouts_and_missing_tables(self):
        for stage in ref.STAGES:
            with self.subTest(stage=stage):
                rows = ref.lifecycle_records(self.soup(stage), stage)
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["stage"], stage)
        maintenance = ref.lifecycle_records(self.soup("maintenance"), "maintenance")[0]
        self.assertEqual(maintenance["name"], "Example Service – Feature")
        self.assertEqual(maintenance["resources"], ref.SOURCES["maintenance"])
        sunset = ref.lifecycle_records(self.soup("sunset"), "sunset")[0]
        self.assertEqual(ref.iso_date(sunset["end_of_support"]), "2027-03-31")
        shutdown = ref.lifecycle_records(self.soup("shutdown"), "shutdown")[0]
        self.assertEqual(shutdown["announcement"], "")
        self.assertEqual(shutdown["resources"], ref.SOURCES["shutdown"])
        with self.assertRaisesRegex(RuntimeError, "lifecycle table"):
            ref.lifecycle_records(ref.parse_html("<table><tr><th>Other</th></tr></table>"), "sunset")
        with self.assertRaisesRegex(ValueError, "Incomplete lifecycle"):
            ref.lifecycle_records(ref.parse_html(
                "<table><tr><th>Service Date</th></tr><tr><td>Example</td><td>Date</td></tr></table>"), "sunset")

    def synthetic_pages(self, state):
        pages = {"endpoints": ref.parse_html("<h2>Services</h2><ul>" + "".join(
            f'<li><a href="{escape(r["url"])}">{escape(r["name"])}</a></li>'
            for r in state["services"]) + "</ul>")}
        for stage, rows in state["lifecycle"].items():
            html = "<table><tr><th>Service</th><th>Date</th><th>Resources</th></tr>"
            for r in rows:
                fields = ([r["announcement"]] if stage != "shutdown" else [])
                fields += [r["end_of_support"]] if stage != "maintenance" else []
                dates = "".join("<td>" + date.fromisoformat(v).strftime("%B %d, %Y") + "</td>" for v in fields)
                html += f'<tr><td>{escape(r["name"])}</td>{dates}<td><a href="{escape(r["resources"])}">Notice</a></td></tr>'
            pages[stage] = ref.parse_html(html + "</table>")
        return pages

    def test_collect_normalizes_full_synthetic_pages_without_writing(self):
        state = snapshot()
        pages = self.synthetic_pages(state)
        before = ref.SOURCE_PATH.read_bytes()
        with patch.object(ref, "get", side_effect=lambda url, fixture, label: pages[label]):
            result = ref.collect()
        self.assertEqual(result["services"], state["services"])
        self.assertEqual(result["lifecycle"], state["lifecycle"])
        self.assertEqual(ref.SOURCE_PATH.read_bytes(), before)
        # The tiny hand-written fixtures are not accepted as a complete refresh.
        with patch.object(ref, "get", side_effect=lambda url, fixture, label: self.soup(label)):
            with self.assertRaisesRegex(ValueError, "Incomplete service directory"):
                ref.collect()


    def test_refresh_saves_json_then_write_and_check_remain_offline(self):
        class FrozenClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2030, 1, 1, tzinfo=tz)

        pages = self.synthetic_pages(snapshot())
        bodies = {ref.SOURCES[key]: (str(page) + " " * 5000).encode("utf-8")
                  for key, page in pages.items()}
        original_render = ref.render
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in ["cloud/aws/services.md", "cloud/aws/lifecycle-mapping.json",
                             "cloud/aws/README.md", "cloud/README.md"]:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ref.ROOT / relative, target)
            manual = "\n<!-- hand-maintained section -->\n"
            readme = root / "cloud/aws/README.md"
            readme.write_text(readme.read_text() + manual)
            source = root / "cloud/aws/catalog-source.json"
            with patch.object(ref, "render", side_effect=lambda state: original_render(state, root)), \
                    patch.object(ref, "datetime", FrozenClock), \
                    patch.object(sys, "stdout", new_callable=StringIO):
                with patch.object(ref, "urlopen", side_effect=lambda request, timeout: BytesIO(bodies[request.full_url])), \
                        patch.object(sys, "argv", ["refresh", "--refresh", "--source", str(source)]):
                    self.assertEqual(ref.main(), 0)
                saved = json.loads(source.read_text())
                self.assertEqual(saved["fetched_on"], "2030-01-01")
                self.assertEqual(saved["services"], snapshot()["services"])
                outputs = original_render(saved, root)
                before = {p: p.read_bytes() for p in [source, *outputs]}
                with patch.object(ref, "get", side_effect=AssertionError("network")), \
                        patch.object(ref, "parse_html", side_effect=AssertionError("HTML parsing")):
                    for mode in ["--write", "--check"]:
                        with patch.object(sys, "argv", ["refresh", mode, "--source", str(source)]):
                            self.assertEqual(ref.main(), 0)
                self.assertEqual(before, {p: p.read_bytes() for p in before})
                self.assertIn(manual, readme.read_text())


if __name__ == "__main__":
    unittest.main()
