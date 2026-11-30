#!/usr/bin/env python3
"""判定表と対象外注記の整合性を検証するオフライン回帰テスト。"""
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

# Allow `python -m unittest` from the repository root as well as direct execution.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_aws_audit_decisions as audit  # noqa: E402


class ExclusionBreakdownTest(unittest.TestCase):
    def setUp(self):
        self.state, self.count, _, _ = audit.audit()

    def assert_breakdown(self, state, count):
        text = audit.render(state, count, [])
        table = [line.split("|")[1:-1] for line in text.splitlines()
                 if line.startswith("| ")][1:8]
        notes = [line for line in text.splitlines() if line.startswith("> - ")]
        self.assertEqual(len(table), len(audit.DIM))
        self.assertEqual(len(notes), len(audit.DIM))
        for dim, row, note in zip(audit.DIM, table, notes):
            with self.subTest(dim=dim):
                expected = Counter(item["status"][dim] for item in state["records"]
                                   if item["status"][dim].startswith("対象外"))
                actual = {"対象外（"+label+"）": int(n) for label, n in
                          re.findall(r"([^：＋＝（]+?)(\d+)件(?=[＋＝])", note)}
                self.assertEqual(actual, dict(expected))
                total = sum(expected.values())
                self.assertEqual(int(row[3]), total)
                self.assertEqual(note.split("：", 1)[0], "> - "+row[0].strip())
                self.assertTrue(note.endswith("＝"+str(total)+"件") if total
                                else note.endswith("なし（0件）"))
                order = [s for s in state["status_values"] if s in expected]
                labels = re.findall(r"([^：＋＝（]+?)\d+件(?=[＋＝])", note)
                self.assertEqual(["対象外（"+label+"）" for label in labels], order)

    def test_current_data_and_chime_sdk(self):
        self.assert_breakdown(self.state, self.count)
        chime = next(item for item in self.state["records"]
                     if item["name"] == "Amazon Chime SDK")
        self.assertEqual(chime["status"], dict.fromkeys(audit.DIM, "未確認"))

    def test_changed_counts_and_dimension_specific_categories(self):
        state = deepcopy(self.state)
        # 描画専用の合成データ。次元ごとに件数・種別を変え、0件も含める。
        categories = ("対象外（ツール）", "対象外（終了済み）",
                      "対象外（物理端末）", "対象外（グローバル）")
        for i, item in enumerate(state["records"]):
            for j, dim in enumerate(audit.DIM):
                item["status"][dim] = categories[(i+j) % len(categories)] if i < j else "未確認"
        count = Counter((dim, status) for item in state["records"]
                        for dim, status in item["status"].items())
        self.assert_breakdown(state, count)

    def test_no_exclusions(self):
        state = deepcopy(self.state)
        for item in state["records"]:
            item["status"] = dict.fromkeys(audit.DIM, "未確認")
        count = Counter({(dim, "未確認"): len(state["records"]) for dim in audit.DIM})
        self.assert_breakdown(state, count)


class DimensionEvidenceTest(unittest.TestCase):
    def test_partial_review_rejects_inconsistent_provenance(self):
        for field, value, message in (
            ("status", "対象外（ツール）", "Invalid dimension evidence"),
            ("sources", [], "Invalid dimension evidence"),
            ("sources", ["https://aws.amazon.com/unrelated/"], "sources not in ledgers"),
            ("verified_on", "9999-01-01", "date in future"),
        ):
            with self.subTest(field=field, value=value):
                fixture = deepcopy(audit.files())
                fact = next(r for r in fixture[2]["records"] if r["key"] == "Amazon SimpleDB")
                fact["dimension_evidence"]["new_customers"][field] = value
                with patch.object(audit, "files", return_value=fixture):
                    with self.assertRaisesRegex(ValueError, message):
                        audit.audit()

    def test_partial_review_does_not_renew_record_freshness(self):
        # 新しい追補があっても、従来の地域・提供段階の根拠は180日超で警告する。
        fixture = deepcopy(audit.files())
        existing_dates = [date.fromisoformat(row["verified_on"])
                          for records in (fixture[0]["records"], fixture[2]["records"])
                          for row in records if row.get("verified_on")]
        as_of = max(date.today(), max(existing_dates)) + timedelta(days=181)
        old_date = (as_of - timedelta(days=181)).isoformat()
        for records in (fixture[0]["records"], fixture[2]["records"]):
            row = next(r for r in records if r["key"] == "Amazon SimpleDB")
            row["verified_on"] = old_date
        fact = next(r for r in fixture[2]["records"] if r["key"] == "Amazon SimpleDB")
        for review in fact["dimension_evidence"].values():
            review["verified_on"] = as_of.isoformat()
        with patch.object(audit, "files", return_value=fixture):
            _, _, stale, _ = audit.audit(as_of.isoformat())
        self.assertIn("Amazon SimpleDB", {name for name, _ in stale})


if __name__ == "__main__":
    unittest.main()
