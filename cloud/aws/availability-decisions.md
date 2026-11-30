# AWS未対応128項目：適用可否・根拠付き判定の進捗

**基準日:** 2026-11-30 / **再検証期限:** 180日超でWARN（CIは失敗させない）

判定値の定義とSSMの扱いは [availability-policy.md](availability-policy.md) を正とします。
公式根拠の全文と確認範囲は [availability-evidence.json](availability-evidence.json)、128件の個別判定・適用理由は [availability-decisions.json](availability-decisions.json)。

## 次元別判定（128行×7次元）

| 次元 | 確認済み | 公式記載なし | 対象外 | 未確認 |
|---|---:|---:|---:|---:|
| 提供段階 | 10 | 3 | 18 | 97 |
| 東京 | 7 | 0 | 22 | 99 |
| 大阪 | 5 | 1 | 22 | 100 |
| 新規顧客受付 | 8 | 0 | 18 | 102 |
| サポートプラン | 1 | 6 | 18 | 103 |
| 事前契約 | 6 | 2 | 18 | 102 |
| 購入経路 | 1 | 6 | 18 | 103 |

> 対象外の内訳：
>
> - 提供段階：ツール8件＋終了済み10件＝18件
> - 東京：ツール8件＋物理端末4件＋終了済み10件＝22件
> - 大阪：ツール8件＋物理端末4件＋終了済み10件＝22件
> - 新規顧客受付：ツール8件＋終了済み10件＝18件
> - サポートプラン：ツール8件＋終了済み10件＝18件
> - 事前契約：ツール8件＋終了済み10件＝18件
> - 購入経路：ツール8件＋終了済み10件＝18件


## 第1段：優先6項目（現時点での根拠状況）

| 項目 | 提供段階 | 東京 / 大阪 | 新規顧客受付 | 公式根拠 |
|---|---|---|---|---|
| VPC Lattice | 確認済み | 確認済み / 確認済み | 確認済み | [AWS 1](https://aws.amazon.com/about-aws/whats-new/2023/03/general-availability-amazon-vpc-lattice/) / [AWS 2](https://aws.amazon.com/vpc/lattice/faqs/) / [AWS 3](https://aws.amazon.com/vpc/lattice/pricing/) / [AWS 4](https://docs.aws.amazon.com/vpc-lattice/latest/ug/what-is-vpc-lattice.html) / [AWS 5](https://aws.amazon.com/vpc/lattice/getting-started/) / [AWS 6](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) |
| Firehose | 確認済み | 確認済み / 確認済み | 確認済み | [AWS 1](https://aws.amazon.com/legal/service-level-agreements/) / [AWS 2](https://aws.amazon.com/about-aws/whats-new/2015/10/introducing-amazon-kinesis-firehose/) / [AWS 3](https://aws.amazon.com/about-aws/whats-new/2024/02/amazon-data-firehose-formerly-kinesis-data-firehose/) / [AWS 4](https://docs.aws.amazon.com/firehose/latest/dev/limits.html) / [AWS 5](https://aws.amazon.com/firehose/pricing/) / [AWS 6](https://aws.amazon.com/firehose/faqs/) / [AWS 7](https://docs.aws.amazon.com/firehose/latest/dev/before-you-begin.html) / [AWS 8](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) / [AWS 9](https://aws.amazon.com/about-aws/whats-new/2017/08/amazon-kinesis-firehose-is-now-available-in-asia-pacific-tokyo-eu-frankfurt-and-us-east-ohio-regions/) / [AWS 10](https://docs.aws.amazon.com/firehose/latest/dev/vpc.html) / [AWS 11](https://aws.amazon.com/jp/blogs/news/aws-asia-pacific-osaka-region-now-open-to-all-with-three-azs-more-services/) |
| AWS Private CA | 確認済み | 確認済み / 確認済み | 確認済み | [AWS 1](https://aws.amazon.com/legal/service-level-agreements/) / [AWS 2](https://aws.amazon.com/blogs/aws/aws-certificate-manager-launches-private-certificate-authority/) / [AWS 3](https://aws.amazon.com/about-aws/whats-new/2025/07/aws-private-ca-issuing-100-million-certificates-ca/) / [AWS 4](https://docs.aws.amazon.com/privateca/latest/userguide/) / [AWS 5](https://aws.amazon.com/private-ca/pricing/) / [AWS 6](https://aws.amazon.com/private-ca/faqs/) / [AWS 7](https://docs.aws.amazon.com/privateca/latest/userguide/setup-aws.html) / [AWS 8](https://docs.aws.amazon.com/privateca/latest/userguide/PcaWelcome.html) |
| Kinesis Data Streams | 確認済み | 確認済み / 確認済み | 確認済み | [AWS 1](https://aws.amazon.com/legal/service-level-agreements/) / [AWS 2](https://aws.amazon.com/about-aws/whats-new/2015/10/amazon-kinesis-extended-data-retention/) / [AWS 3](https://aws.amazon.com/about-aws/whats-new/2026/09/kinesis/service-managed-partition-keys/) / [AWS 4](https://docs.aws.amazon.com/streams/latest/dev/large-records.html) / [AWS 5](https://aws.amazon.com/kinesis/data-streams/pricing/) / [AWS 6](https://aws.amazon.com/kinesis/data-streams/faqs/) / [AWS 7](https://docs.aws.amazon.com/streams/latest/dev/before-you-begin.html) / [AWS 8](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) |
| Amazon ML | 公式記載なし | 未確認 / 未確認 | 確認済み | [AWS 1](https://docs.aws.amazon.com/machine-learning/latest/dg/what-is-amazon-machine-learning.html) / [AWS 2](https://docs.aws.amazon.com/machine-learning/latest/dg/accessing-amazon-machine-learning.html) / [AWS 3](https://docs.aws.amazon.com/machine-learning/latest/dg/pricing.html) / [AWS 4](https://docs.aws.amazon.com/machine-learning/latest/dg/regions-and-endpoints.html) / [AWS 5](https://docs.aws.amazon.com/general/latest/gr/machinelearning.html) |
| Amazon SimpleDB | 公式記載なし | 確認済み / 公式記載なし | 未確認 | [AWS 1](https://aws.amazon.com/simpledb/faqs/) / [AWS 2](https://docs.aws.amazon.com/AmazonSimpleDB/latest/DeveloperGuide/Endpoints.html) / [AWS 3](https://aws.amazon.com/simpledb/pricing/) / [AWS 4](https://docs.aws.amazon.com/AmazonSimpleDB/latest/DeveloperGuide/Welcome.html) / [AWS 5](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) / [AWS 6](https://docs.aws.amazon.com/general/latest/gr/sdb.html) / [AWS 7](https://docs.aws.amazon.com/AmazonSimpleDB/latest/DeveloperGuide/DocumentHistory.html) / [AWS 8](https://aws.amazon.com/simpledb/getting-started/) / [AWS 9](https://aws.amazon.com/blogs/database/export-amazon-simpledb-domain-data-to-amazon-s3/) |

## 実施上の制限と次段階

- SSMの読取専用OIDCロールは未接続。実際のSSMパラメータ取得結果が無い段階では、リージョンをSSMにより確定しません。
- 第2段＝独立サービス候補、第3段＝親子機能・専門API、第4段＝ツール・グローバル・終了済みの適用可否判定。
- 「対象外（ツール）」や「対象外（終了済み）」でもサポート・移行義務の調査が必要な場合があります。
- 金額・最低利用期間は転載せず [availability-evidence.json](availability-evidence.json) の公式料金URLを使用します。

**再確認期限切れ:** なし（判定済みの根拠のみを対象とした判定）
