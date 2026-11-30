#!/usr/bin/env python3
"""Rebuild a source-scoped AWS General Reference service inventory.

Data sources are official AWS General Reference pages for service endpoints,
Maintenance, Sunset, and Full Shutdown. This is NOT a list of every marketed
product or every feature, and a service with an endpoint is NOT necessarily GA.
"""
from __future__ import annotations

from datetime import datetime, timezone, date
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen
import argparse
import json
import re
import sys
from aws_lifecycle import EXPIRED_SUNSET_LABEL, LIFECYCLE_LABELS


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://docs.aws.amazon.com/general/latest/gr/"
SOURCES = {
    "endpoints": BASE + "aws-service-information.html",
    "maintenance": BASE + "maintenance_services.html",
    "sunset": BASE + "sunset_services.html",
    "shutdown": BASE + "full_shutdown_services.html",
}
# Source-of-truth aliases are curated and reviewed separately.
MAPPING = json.loads((ROOT / "cloud/aws/lifecycle-mapping.json").read_text(encoding="utf-8"))

CURATED_MAP = {
    "AWS Organizations": "Organizations",
    "AWS Control Tower": "AWS Control Tower",
    "AWS Service Catalog": "AWS Service Catalog endpoints and quotas",
    "AWS Resource Access Manager (RAM)": "AWS RAM",
    "AWS Audit Manager": "Audit Manager",
    "AWS Well-Architected Tool": "AWS Well-Architected",
    "Amazon Route 53 Application Recovery Controller": "ARC",
    "AWS Resilience Hub": "Resilience Hub",
    "AWS AppSync": "AWS AppSync",
    "Amazon EventBridge Pipes": "EventBridge Pipes",
    "Amazon Simple Email Service (SES)": "Amazon SES",
    "AWS End User Messaging": "AWS End User Messaging",
    "Amazon Braket": "Braket",
    "AWS Ground Station": "AWS Ground Station",
    "AWS IoT Greengrass": "AWS IoT Greengrass V2",
    "AWS Deadline Cloud": "AWS Deadline Cloud",
    "AWS HealthImaging": "HealthImaging",
    "AWS Clean Rooms": "AWS Clean Rooms",
    # AWS Artifact, Amazon Connect, AWS Quick, Amazon Nova are deliberately
    # not forced onto unrelated endpoints.
}

def get(url: str, fixture: Path | None, label: str):
    if fixture is not None:
        raw = (fixture / (label + ".html")).read_bytes()
    else:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0 knowledge-audit/1.0",
                                        "Accept-Language": "en-US,en;q=0.8"})
        with urlopen(request, timeout=45) as response:
            raw = response.read()
    if len(raw) < 5000:
        raise RuntimeError(f"{label}: incomplete official source ({len(raw)} bytes)")
    return parse_html(raw)


def parse_html(raw):
    # Offline JSON rendering/checking needs only the standard library.
    try:
        from bs4 import BeautifulSoup
    except ImportError as error:
        raise RuntimeError("HTML parsing needs beautifulsoup4; install it before --refresh") from error
    return BeautifulSoup(raw, "html.parser")


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\u00a0", " ")).strip()

def catalog_records(soup):
    candidates = [h for h in soup.find_all(re.compile("^h[1-6]$"))
                  if clean(h.get_text(" ", strip=True)) == "Services"]
    if not candidates:
        raise RuntimeError("Cannot find Services heading in official index")
    heading = candidates[-1]
    ul = heading.find_next("ul")
    if not ul:
        raise RuntimeError("Cannot find Services list after heading")
    records = []
    for li in ul.find_all("li", recursive=False):
        anchor = li.find("a", href=True)
        if not anchor:
            continue
        name, url = clean(anchor.get_text(" ", strip=True)), urljoin(SOURCES["endpoints"], anchor["href"])
        if not name or not url.startswith("https://docs.aws.amazon.com/"):
            continue
        records.append((name, url))
    return records

def lifecycle_records(soup, stage: str):
    tables = soup.find_all("table")
    selected = next((t for t in tables if
                     "Service" in clean(t.get_text(" ", strip=True))[:200] and
                     ("Date" in clean(t.get_text(" ", strip=True))[:250])), None)
    if selected is None:
        raise RuntimeError(f"{stage}: cannot find official lifecycle table")
    out = []
    for tr in selected.find_all("tr"):
        cols = tr.find_all("td")
        if not cols:
            continue
        vals = [clean(c.get_text(" ", strip=True)) for c in cols]
        if len(vals) < (3 if stage == "sunset" else 2) or not vals[0]:
            raise ValueError("Incomplete lifecycle table row: " + stage)
        # Maintenance (service, announcement, resources)
        # Sunset (service, announcement, end-of-support, resources)
        # Shutdown (service, end-of-support, resources)
        announced = vals[1] if stage in ("maintenance", "sunset") else ""
        ended = vals[2] if stage == "sunset" else (vals[1] if stage == "shutdown" else "")
        links = [urljoin(SOURCES[stage], a["href"]) for a in tr.find_all("a", href=True)]
        out.append({"name": vals[0], "stage": stage, "announcement": announced,
                    "end_of_support": ended, "resources": links[0] if links else SOURCES[stage]})
    return out

def esc(s: str) -> str:
    return s.replace("|", r"\|").replace("\n", " ")

def iso_date(value: str) -> str:
    if not value:
        return "—"
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return datetime.strptime(value, "%B %d, %Y").date().isoformat()


def feature_lifecycle(index_name: str, rows, mapping=MAPPING):
    """Only explicit service parents and an exact feature-name boundary."""
    prefixes = [index_name] + mapping["feature_prefixes"].get(index_name, [])
    exact = set(mapping["feature_exact"].get(index_name, []))
    return [r for r in rows if r["name"] in exact
            or any(r["name"].startswith((prefix + " – ", prefix + " - "))
                   for prefix in prefixes)]


def date_state(row, today):
    stage = row["stage"]
    if stage != "sunset":
        return LIFECYCLE_LABELS[stage]
    try:
        expires = datetime.fromisoformat(iso_date(row["end_of_support"])).date()
    except ValueError:
        return LIFECYCLE_LABELS[stage]
    if expires <= today:
        return EXPIRED_SUNSET_LABEL
    return LIFECYCLE_LABELS[stage]

def render(snapshot, root=ROOT):
    """Return generated documents without fetching or writing anything."""
    validate_snapshot(snapshot)
    today = date.fromisoformat(snapshot["fetched_on"])
    services = [(r["name"], r["url"]) for r in snapshot["services"]]
    lists = {stage: [dict(row, stage=stage) for row in snapshot["lifecycle"][stage]]
             for stage in STAGES}
    lifecycle_rows = [r for stage in STAGES for r in lists[stage]]
    mapping = json.loads((root / "cloud/aws/lifecycle-mapping.json").read_text(encoding="utf-8"))
    outputs = {}
    for item in lifecycle_rows:
        item["state"] = date_state(item, today)
    # Preserve the complete lifecycle records including features not in the
    # endpoint directory (do not silently suppress or conflate them).
    stages = {key: {r["name"]: r for r in lst} for key, lst in lists.items()}
    def get_lifecycle(name):
        lookup = mapping["direct_service_names"].get(name, name)
        for stage in ("shutdown", "sunset", "maintenance"):
            if lookup in stages[stage]:
                return stages[stage][lookup]
        return None

    ids = {name for name, _ in services}
    aws_services = (root / "cloud/aws/services.md").read_text(encoding="utf-8")
    before_moves = aws_services.split("## 横断比較へ移動した項目")[0]
    curated = [clean(line.split("|")[1]) for line in before_moves.splitlines()
               if line.startswith("| ") and not line.startswith("| サービス |")]
    if len(curated) != len(set(curated)) or len(curated) < 20:
        raise RuntimeError("Curated AWS inventory is unexpectedly changed")
    for original, reference in CURATED_MAP.items():
        if original not in curated or reference not in ids:
            raise RuntimeError(f"Invalid curated manual mapping: {original} => {reference}")

    out = root / "cloud/aws"
    catalog = [
        "# AWS General Reference：エンドポイント・クォータ掲載サービス全件", "",
        f"**取得日 (UTC):** {today}  ",
        f"**公式出典:** [Service endpoints and quotas]({SOURCES['endpoints']})  ",
        f"**収録数:** **{len(services)}件**（公式Services一覧の全リンク）", "",
        "> この表はAWS公式General Referenceに掲載された**エンドポイント・クォータ参照項目**の全件です。",
        "> 提供中の商用製品一覧、GA製品数、全SKU、すべてのAWS機能と同義ではありません。",
        "> 終了済みのサービスも出典に残るため、掲載されているだけで新規導入可能とは判断できません。", "",
        "[ライフサイクル台帳](lifecycle.md) / [既存独自一覧との突合](coverage.md) / [AWS公式Products](https://aws.amazon.com/products/)", "",
        "機能だけがMaintenance/Sunset/終了済みであっても、サービス本体の終了とは断定しません。", "",
        "| # | 公式参照名 | エンドポイント・クォータ | 公式ライフサイクル掲載（本体と機能を区別） |",
        "|---:|---|---|---|"
    ]
    for i, (name, url) in enumerate(services, 1):
        row = get_lifecycle(name)
        if row:
            status = f"[{row['state']}]({SOURCES[row['stage']]})"
        else:
            sub_features = feature_lifecycle(name, lifecycle_rows, mapping)
            if sub_features:
                stages_found = sorted({x["stage"] for x in sub_features},
                                      key=("maintenance", "sunset", "shutdown").index)
                labels = " / ".join(LIFECYCLE_LABELS[s] for s in stages_found)
                status = f"[機能単位の掲載あり（{labels}）](lifecycle.md)（本体のGA判定不可）"
            else:
                status = "該当記載なし（GA判定不可）"
        catalog.append(f"| {i} | {esc(name)} | [公式]({url}) | {status} |")
    outputs[out / "catalog.md"] = "\n".join(catalog)+"\n"

    changes = [
        "# AWS公式ライフサイクル全件", "",
        f"**取得日 (UTC):** {today}", "",
        "公式のMaintenance/Sunset/Full Shutdownページの各表を全件収録。",
        "**状態はライフサイクル表への掲載であり、製品と個別機能が混在**しています。",
        "終了日を過ぎていてもSunset表に残る場合は、Full Shutdownと推測せず公式の掲載分類を残します。",
        "**発表日 ≠ 新規受付停止日。** App Runnerは2026-03-31発表、2026-04-30から新規顧客利用不可。[AWS公式](https://aws.amazon.com/about-aws/whats-new/2026/03/aws-service-availability/)。この台帳の発表日は受付停止の実効日ではありません。", "",
        f"- [Maintenance]({SOURCES['maintenance']}): **{len(lists['maintenance'])}件**",
        f"- [Sunset]({SOURCES['sunset']}): **{len(lists['sunset'])}件**",
        f"- [Full Shutdown]({SOURCES['shutdown']}): **{len(lists['shutdown'])}件**",""]
    for stage in ("maintenance", "sunset", "shutdown"):
        titles = LIFECYCLE_LABELS
        changes += [f"## {titles[stage]} — {len(lists[stage])}件", "",
                    "| AWS公式掲載名（サービス・機能） | 発表日 | サポート終了日 | 公式根拠 |",
                    "|---|---|---|---|"]
        for row in lists[stage]:
            changes.append(f"| {esc(row['name'])} | {iso_date(row['announcement'])} | "
                           f"{iso_date(row['end_of_support'])} | [公式]({row['resources']}) |")
        changes.append("")
    outputs[out / "lifecycle.md"] = "\n".join(changes)+"\n"

    # All lifecycle rows should be visible even when the official endpoints
    # directory has no parent. Matching is deliberately conservative.
    linked = set()
    for name, _ in services:
        exact_service = mapping["direct_service_names"].get(name, name)
        for key in ("maintenance", "sunset", "shutdown"):
            if exact_service in stages[key]:
                linked.add((key, exact_service))
        for row in feature_lifecycle(name, lifecycle_rows, mapping):
            linked.add((row["stage"], row["name"]))
    unmatched = [row for row in lifecycle_rows
                 if (row["stage"], row["name"]) not in linked]
    unmatched_doc = [
        "# AWSライフサイクル：General Referenceと紐付かない項目", "",
        f"**取得日 (UTC):** {today}  ",
        f"**未対応:** **{len(unmatched)} / {len(lifecycle_rows)}件**", "",
        "照合は [lifecycle-mapping.json](lifecycle-mapping.json) の明示的な別名と、"
        "サービス名＋区切り記号（– / -）による機能名だけを対象にしています。",
        "未対応は**製品が存在しない・終了したという意味ではありません**。"
        "AWSが目録とは別名称で案内する機能や、別の商用製品が含まれます。",
        "分類を追加する場合は推測で前方一致を広げず、マッピングを手動で確認してください。", "",
        "| 公式ステータス | ライフサイクル記載名 | 公式出典 |",
        "|---|---|---|"
    ]
    for row in unmatched:
        unmatched_doc.append(
            f"| {LIFECYCLE_LABELS[row['stage']]} | {esc(row['name'])} | "
            f"[AWS公式]({row['resources']}) |")
    outputs[out / "lifecycle-unmatched.md"] = "\n".join(unmatched_doc)+"\n"

    coverage = [
        "# AWS個別一覧と公式エンドポイント目録の対応", "",
        f"**取得日:** {today} / [公式目録](catalog.md) / [既存の個別サービス一覧](services.md) / [横断比較](../service-comparison.md)", "",
        "独自一覧の22件をAWS General Referenceの見出しと突合します。公式目録にないことは、",
        "**製品が存在しないことの証明ではありません**（AWS ArtifactやAWS Quickなど）。",
        "表記ゆれは根拠なしの部分一致を避け、手動確認した1対1の名前マップだけ使います。", "",
        "| 個別一覧の名称 | 公式General Reference参照名 | 突合 |",
        "|---|---|---|"]
    matched = set()
    for name in curated:
        reference = CURATED_MAP.get(name, name)
        present = reference in ids
        if present:
            matched.add(reference)
        coverage.append(f"| {esc(name)} | {esc(reference) if present else '対象カタログに記載なし'} | "
                        f"{'照合済み' if present else 'General Referenceの範囲外（公式資料で確認済み）'} |")
    coverage += ["", f"**個別一覧との照合:** {len(matched)} / {len(curated)}件", "",
                 "## 独立サービスかどうか・横断比較への振り分けの残課題", "",
                 "公式エンドポイント目録の各項目は**API/機能群**を含みます。"
                 "このカタログの全件収録と、他社比較への分類完了は別の作業です。", "",
                 "上記の個別22件以外も[公式エンドポイントカタログ](catalog.md)で全件検索できます。"
                 "機械的な文字列一致で50項目の5社比較へ流し込むことはしません。", ""]
    coverage += [
        "## エンドポイント一覧にない既存AWS独自項目の一次資料", "",
        "| 名称 | AWS公式資料 | 目録での扱い |",
        "|---|---|---|",
        "| AWS Artifact | [公式FAQ](https://aws.amazon.com/artifact/faq/) | コンプライアンス資料取得ポータル。専用エンドポイント項目とは別 |",
        "| Amazon Connect | [Connect Customerの製品概要](https://docs.aws.amazon.com/connect/latest/adminguide/what-is-amazon-connect.html) | Amazon Connectは製品群。General ReferenceのConnect Customer等と同一視しない |",
        "| AWS Quick | [2026-11-09改称告知](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-quick-aws-quick/) | AWS Quick Sightは一部機能で、AWS Quick全体とは異なる |",
        "| Amazon Nova | [Amazon Nova公式](https://aws.amazon.com/nova/) | 基盤モデル・関連サービス群。単独のエンドポイントサービス名ではない |",
        "",
        "これら4件は存在しないという意味ではなく、**採録基準となるAWS General Referenceの外側にある**という意味です。", ""
    ]
    outputs[out / "coverage.md"] = "\n".join(coverage)

    # README prose is maintained by hand. Update only owned metadata.
    readme = (out / "README.md").read_text(encoding="utf-8")
    def replace_one(text, pattern, replacement):
        result, count = re.subn(pattern, lambda _: replacement, text)
        if count != 1:
            raise ValueError("Cannot locate one README metadata field: " + pattern)
        return result
    readme = replace_one(readme, r"General Referenceの \*\*\d+件\*\*",
                         f"General Referenceの **{len(services)}件**")
    readme = replace_one(readme, r"Maintenance \*\*\d+件\*\*、Sunset \*\*\d+件\*\*、Full Shutdown \*\*\d+件\*\*",
                         f"Maintenance **{len(lists['maintenance'])}件**、Sunset **{len(lists['sunset'])}件**、Full Shutdown **{len(lists['shutdown'])}件**")
    readme = replace_one(readme, r"未対応 \*\*\d+ / \d+件\*\*",
                         f"未対応 **{len(unmatched)} / {len(lifecycle_rows)}件**")
    readme = replace_one(readme, r"General Reference \*\*\d+項目\*\*",
                         f"General Reference **{len(services)}項目**")
    readme = replace_one(readme, r"取得記録（取得日\d{4}-\d{2}-\d{2} UTC）",
                         f"取得記録（取得日{today} UTC）")
    outputs[out / "README.md"] = readme
    shared = root / "cloud/README.md"
    outputs[shared] = replace_one(shared.read_text(encoding="utf-8"),
                                  r"General Reference\d+項目",
                                  f"General Reference{len(services)}項目")
    return outputs


STAGES = ("maintenance", "sunset", "shutdown")
SOURCE_PATH = ROOT / "cloud/aws/catalog-source.json"


def checked_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Expected an ISO date: " + repr(value))
    return date.fromisoformat(value)


def validate_snapshot(snapshot):
    """Reject partial or malformed parsed data before any file is changed."""
    if (not isinstance(snapshot, dict) or snapshot.get("schema_version") != 1
            or snapshot.get("sources") != SOURCES):
        raise ValueError("Unknown snapshot schema or official source URLs")
    checked_date(snapshot.get("fetched_on"))
    services = snapshot.get("services")
    if not isinstance(services, list) or not 220 <= len(services) <= 500:
        raise ValueError("Incomplete service directory or unexpected count")
    names = []
    for row in services:
        if (not isinstance(row, dict) or set(row) != {"name", "url"} or not isinstance(row["name"], str)
                or not row["name"] or row["name"] != clean(row["name"])
                or not isinstance(row["url"], str)
                or not row["url"].startswith("https://docs.aws.amazon.com/")):
            raise ValueError("Invalid service directory row: " + repr(row))
        names.append(row["name"])
    if len(set(names)) != len(names):
        raise ValueError("Duplicate endpoint directory labels")
    if not {"Amazon EC2", "Amazon S3", "Lambda", "Amazon RDS", "IAM"}.issubset(names):
        raise ValueError("Missing essential service directory entries")
    groups = snapshot.get("lifecycle")
    if not isinstance(groups, dict) or set(groups) != set(STAGES):
        raise ValueError("Missing lifecycle stage")
    for stage, rows in groups.items():
        if not isinstance(rows, list) or len(rows) < {"maintenance": 30, "sunset": 12, "shutdown": 35}[stage]:
            raise ValueError("Suspiciously few lifecycle rows: " + stage)
        seen = set()
        for row in rows:
            if (not isinstance(row, dict) or set(row) != {"name", "announcement", "end_of_support", "resources"}
                    or not isinstance(row["name"], str) or not row["name"]
                    or row["name"] != clean(row["name"]) or row["name"] in seen
                    or not isinstance(row["resources"], str)
                    or not re.match(r"https://[^/\s]+/", row["resources"])):
                raise ValueError("Invalid or duplicate lifecycle row: " + repr(row))
            seen.add(row["name"])
            for field in ("announcement", "end_of_support"):
                if row[field] is not None:
                    checked_date(row[field])
            if stage in ("maintenance", "sunset") and row["announcement"] is None:
                raise ValueError("Missing announcement date: " + row["name"])
            if stage in ("sunset", "shutdown") and row["end_of_support"] is None:
                raise ValueError("Missing support end date: " + row["name"])


def collect(fixture_dir=None):
    """Fetch and parse four pages; keep only normalized facts, never HTML."""
    pages = {key: get(url, fixture_dir, key) for key, url in SOURCES.items()}
    snapshot = {
        "schema_version": 1,
        "fetched_on": datetime.now(timezone.utc).date().isoformat(),
        "sources": SOURCES.copy(),
        "services": [{"name": name, "url": url}
                     for name, url in catalog_records(pages["endpoints"])],
        "lifecycle": {},
    }
    for stage in STAGES:
        rows = lifecycle_records(pages[stage], stage)
        snapshot["lifecycle"][stage] = [
            {"name": r["name"],
             "announcement": iso_date(r["announcement"]) if r["announcement"] else None,
             "end_of_support": iso_date(r["end_of_support"]) if r["end_of_support"] else None,
             "resources": r["resources"]} for r in rows]
    validate_snapshot(snapshot)
    return snapshot


def apply_outputs(outputs, check=False):
    if check:
        mismatches = [str(path) for path, text in outputs.items()
                      if not path.exists() or path.read_bytes() != text.encode("utf-8")]
        if mismatches:
            raise ValueError("Generated files differ from saved JSON; run --write:\n" + "\n".join(mismatches))
    else:
        for path, text in outputs.items():
            path.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--refresh", action="store_true", help="Fetch AWS pages, save JSON, then render")
    mode.add_argument("--write", action="store_true", help="Render saved JSON without network access")
    mode.add_argument("--check", action="store_true", help="Check generated files against saved JSON; no writes or network")
    parser.add_argument("--source", type=Path, default=SOURCE_PATH, help="Parsed snapshot JSON")
    parser.add_argument("--fixture-dir", type=Path, help="Full HTML fixtures for --refresh parser tests only")
    args = parser.parse_args()
    if args.fixture_dir is not None and not args.refresh:
        parser.error("--fixture-dir requires --refresh")
    try:
        snapshot = collect(args.fixture_dir) if args.refresh else json.loads(args.source.read_text(encoding="utf-8"))
        outputs = render(snapshot)
        # Validate source and render all outputs before saving any changed data.
        if args.refresh:
            args.source.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        apply_outputs(outputs, check=args.check)
    except (ValueError, RuntimeError, OSError) as error:
        print("ERROR:", error, file=sys.stderr)
        return 1
    print("OK:", "checked" if args.check else "rendered", len(snapshot["services"]),
          "references; snapshot date", snapshot["fetched_on"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
