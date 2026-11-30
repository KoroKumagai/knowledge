# AWS公式サービス目録の監査

**取得日:** 2026-11-14

Cloudflareで採用した「全件の公式目録」と「編集された独自・横断比較」を分ける方針をAWSにも適用。

| ファイル | 役割 |
|---|---|
| [products.md](products.md) | 公式Products検索のサービス区分 **237カード** を全件収録（2026-11-14 UTC、32カテゴリ） |
| [products-source.json](products-source.json) | 公式サイト内部の検索エンドポイントの totalHits・取得日・製品ID・掲載名・URL・カテゴリの取得記録 |
| [products-coverage.md](products-coverage.md) | Products **237カード** とGeneral Reference **269項目**を相互照合。未対応を残す |
| [open-items.md](open-items.md) | **未対応33カードと95参照項目**の暫定分類、GA・東京/大阪リージョン・契約条件の検証台帳（**公式根拠付き個別確認22件**） |
| [open-items-classification.json](open-items-classification.json) | 対応未確定128項目の原票ID付き分類データ（独立サービス／機能／開発ツール／旧製品など） |
| [availability-evidence.json](availability-evidence.json) | 公式根拠に基づくGA・リージョン・契約条件の確認記録と未確認の区別 |
| [availability-decisions.md](availability-decisions.md) | 未対応128件×7次元の確認済み／公式記載なし／対象外／未確認の進捗と第1段6項目 |
| [availability-decisions.json](availability-decisions.json) | 128レコードの7次元判定データとAWS公式ソース、検証日 |
| [availability-policy.md](availability-policy.md) | 判定の定義、180日WARN、契約条件の範囲、SSM公開パラメータのOIDC PoCと安全境界 |
| [products-mapping.json](products-mapping.json) | 同一名称でない場合の手動確認済み別名／非同等の製品群・機能の分類 |
| [catalog-source.json](catalog-source.json) | General Referenceの解析済み取得記録（取得日2026-11-14 UTC）。名前・URL・発表日・終了日を保存し、再描画と検証の入力にする |
| [catalog.md](catalog.md) | General Referenceの **269件**（サービスエンドポイント/クォータ一覧）の全件採録 |
| [lifecycle.md](lifecycle.md) | Maintenance **56件**、Sunset **16件**、Full Shutdown **62件** の公式表を全件採録 |
| [lifecycle-unmatched.md](lifecycle-unmatched.md) | 未対応 **73 / 134件** の明示的な照合残と一次資料。マッピングは [lifecycle-mapping.json](lifecycle-mapping.json) で管理 |
| [coverage.md](coverage.md) | 既存[個別一覧](services.md)22件と公式参照名の突合。移動済みの項目は[横断表](../service-comparison.md)で管理 |
| [services.md](services.md) | AWS独自・個別扱いの人手で編集した一覧（全製品カタログとは別） |

## スコープの境界

- **全件の範囲はGeneral Reference「Service endpoints and quotas」ページのServices節です。**
- **公式Productsのserviceタグ付きカード237件**も収録済み。Productsページが使用する**非公開・仕様保証のない検索エンドポイント**から取得し、`totalHits`と取得件数の一致を検証しています。ただしAWS公式の全機能・全SKU・Marketplace製品・全GAサービスの総数ではありません。
- 製品のサブ機能・API・マーケットプレイス商品・リージョン・SKUと、エンドポイント・クォータの掲載項目は同じ粒度ではありません。
- AWSのライフサイクル表は**サービスと機能の両方**を含みます。終了日を過ぎたSunset掲載項目も、正式なFull Shutdown掲載がなければ推測で改分類しません。
- ライフサイクルの個別機能を本体に結び付ける際は、明示的な別名/完全一致/境界付き接頭辞のみを使います。未照合は別表で可視化し、製品本体の新規提供を保証しません。
- Products台帳ではサービス本体の状態と、**製品が利用する関連サービスの状態**を区別します。関連サービスはMaintenance／Sunset／Full Shutdownの各段階を表示できますが、関連サービスの終了が製品本体の終了を意味するわけではありません。製品本体の明示的な別名は [products-mapping.json](products-mapping.json) の `lifecycle_aliases` のみで管理し、対象外（終了済み）の判定でも同じ定義を参照します。関連・依存関係は同ファイルの `lifecycle_related` で管理し、本体の終了判定には使用しません。General Reference側のサービス別名は [lifecycle-mapping.json](lifecycle-mapping.json) の `direct_service_names` で別に管理します。
- 出典に掲載されていないサービスや、新しい製品名への移行があっても、そのサービスが存在しないとは判断できません。

## 公式ProductsとGeneral Referenceの差分（2026-11-14 UTC）

- AWS Products：**237カード**。同名でもIDが異なるカードがあります（AWS DevOps Agent、Amazon SageMaker AIが各2枚）。
- General Reference：**269参照項目**。両者は同じ単位ではなく、マーケティング製品の一部はエンドポイントとして独立していません。
- 突合：[products-coverage.md](products-coverage.md) に**同名75件、確認済み別名101件、関連・別粒度28件、目録外・未対応33件**を記録。269項目側の未対応は95件。
- AWS公式Productsに残る旧名称「AWS Personal Health Dashboard」は、2022年の[AWS Health Dashboardへの改称](https://docs.aws.amazon.com/health/latest/ug/doc-history.html)に基づきGeneral ReferenceのAWS Healthへ対応。
- Amazon DocumentDBの製品名に含まれる `compatability` は公式掲載の誤字をそのまま収録（原文ママ）。
- AWS公式のマーケティング分類（badge）をそのまま採録。分類名に不自然なものがあっても独自の推測で書き換えません。
- AWS公式サイト内部の検索エンドポイントには [Kiro](https://kiro.dev/) のような外部ドメインの製品ページも登録されています。ドメインだけで除外せず、発見元の公式データと製品IDを保持します。
- **Productsへの掲載は新規利用可能・GAの証明ではありません。** 停止品の採用判断は[lifecycle.md](lifecycle.md)と個別の公式発表を確認します。
- **旧Amazon Glacier（vault型）**は、公式資料の参照関係を照合し「Amazon S3 Glacier Direct」（Maintenance）へ台帳上で対応付けています。正式改称という主張ではありません。2025-12-15から新規顧客受付停止、既存データは継続アクセス可能で移行は必須ではありません。**S3 Glacierストレージクラスとは別**。[公式料金](https://aws.amazon.com/s3/glacier/pricing/) / [公式Developer Guide（PDF p.x）](https://docs.aws.amazon.com/pdfs/amazonglacier/latest/dev/glacier-dg.pdf#page=10)。
- [products-coverage.md](products-coverage.md) は**Maintenance・Sunset・Full Shutdownを、General Referenceとの照合状況に関係なく表示**します。照合済みと提供中を混同せず、関連サービスの終了を製品本体の終了と混同しないようにしています。
- [products.md](products.md)ではライフサイクルの列を追加し、**サービス本体に完全一致（または明示的別名）したMaintenance・Sunset・Full Shutdown**を表示。SageMakerなどの一部機能の終了を、親サービス全体の終了とは扱いません。
- **QLDBの正式名称差**も手動別名で照合。[AWS Full Shutdown一覧](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html)に掲載されています。

## 旧vault型Glacierの対応根拠（2026-11-15確認）

[公式Maintenance一覧](https://docs.aws.amazon.com/general/latest/gr/maintenance_services.html)の「Amazon S3 Glacier Direct」行のResourcesは[AWSソリューションガイダンス「Data Transfer from Amazon S3 Glacier vaults to Amazon S3」](https://aws.amazon.com/solutions/guidance/data-transfer-from-amazon-s3-glacier-vaults-to-amazon-s3/)です。[Pricing](https://aws.amazon.com/s3/glacier/pricing/)の「Move from Glacier Vaults to S3 Glacier storage classes」も、同じソリューションの[公式移行ガイド](https://docs.aws.amazon.com/solutions/data-transfer-from-amazon-s3-glacier-vaults-to-amazon-s3/)へ案内します（URLはResourcesと異なり、ソリューションのドキュメント側）。その[実装ガイド](https://docs.aws.amazon.com/solutions/latest/data-transfer-from-amazon-s3-glacier-vaults-to-amazon-s3/overview.html)は、移行元をAmazon Glacierのvault、移行先をAmazon S3のbucket・storage classとして区別しています。この参照関係を `lifecycle-mapping.json` の `direct_service_evidence` に記録し、対応表を維持します。名称の類似や導入事例ブログを根拠にはしません。

Maintenance行の2025-10-07は発表日です。新規受付停止の実効日2025-12-15はPricingで確認し、混同しません。Developer GuideのHTML版は今回取得できず、公式PDF版の冒頭注意書き（印刷ページx）と「What Is Amazon Glacier?」（p.1）を参照しました。東京・大阪などの個別提供条件は引き続き未確認です。

## 現行名称の注意（2026-11時点）

- **AWS Quick** は2026-11-09に旧Amazon Quickから改称。AWS Quick SightはそのBI機能。既存QuickSight APIと概念上別のため、公式参照表の名称を強制的に置換しません。
  [公式告知](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-quick-aws-quick/)
- **Amazon Pinpoint** は2026-10-30にサポート終了。
  [AWS公式](https://docs.aws.amazon.com/pinpoint/latest/userguide/migrate.html)
- **AWS App Mesh / AWS Proton / AWS WAF Classic** は2026年にサポート終了した製品。公式目録に残っていても新規採用を推奨しません。
  [AWS公式ライフサイクル](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html)

## 公式名称と公式サイトの更新差

- **AWS Quick**：公式発表のとおり2026-11-09に改称。Products APIでは「AWS Quick」が掲載される一方、「Amazon QuickSight」の旧表示名が残っています。これは [AWS Quick Sight](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-quick-aws-quick/) との**確認済み別名**としてマッピングしています。マーケティング表示を黙って書き換えていません。
- **AWS App Mesh**：Products APIには掲載されますが、ライフサイクルではFull Shutdown。GA/契約可能性をAPI掲載だけで判断してはいけません。
- **Amazon WorkSpaces Thin Client**：AWS公式Sunsetでは「Amazon WorkSpaces – Thin Client」と掲載。名前の差を明示的に対応付け、**2027-03-31終了予定**として表示します。
- **AWS IoT Button**：関連する**AWS IoT 1-Click**は2025-01-29にFull Shutdownですが、IoT Button本体の終了とは区別します。
- **Amazon QLDB**：General Referenceの対応先未確定でも、公式Full Shutdown（2025-07-31）は[products-coverage.md](products-coverage.md)に注記します。

## 更新手順

### Productsの製品カードと差分表

- `python scripts/refresh_aws_marketing_products.py`：AWS公式Productsページで使われる**内部検索エンドポイント（非公開・仕様保証なし）**の `service` 区分全件を取得。形式・件数・IDが一致しなければ失敗させ、取得不完全なデータを正常扱いしない。
- `python scripts/check_aws_marketing_products.py`：公式取得記録、各製品のライフサイクル、General Reference差分、対応定義、README件数を検証。
- GitHub Actions **Propose AWS marketing Products refresh**：手動実行で取得・検証し、結果をレビュー用PRにする。mainへの直接push・自動マージなし。
- `GITHUB_TOKEN`によるPR作成では別のPR CIが自動起動しないため、**PR作成前に全チェックを実行**。リポジトリのPR作成権限が必要。Workflowの手動起動～PR生成までのE2Eテストは未実施。

### General Reference・ライフサイクル

- **取得・JSON保存・描画:** `python scripts/refresh_aws_service_catalog.py --refresh`。公式4ページを取得・解析し、構造・件数の下限・必須項目・重複・日付を検査してから `catalog-source.json` と4つのMarkdownを更新。HTMLは保存しません。取得時のみ `beautifulsoup4` が必要です。
- **取得済みJSONから再描画:** `python scripts/refresh_aws_service_catalog.py --write`。AWSへの接続なしで `catalog.md`、`lifecycle.md`、`lifecycle-unmatched.md`、`coverage.md` を生成し、READMEの管理対象メタデータだけを同期します。READMEの手動説明やProducts側の取得日は上書きしません。
- **生成物の一致検証:** `python scripts/refresh_aws_service_catalog.py --check`。保存済みJSONから生成した4文書の全バイトとREADMEの管理対象メタデータを照合。不一致は失敗し、ファイルは変更しません。`--write` と `--check` は標準ライブラリだけで動作します。
- **HTML解析テスト:** `python -m pip install beautifulsoup4` を事前に実行し、`python scripts/test_aws_service_catalog.py`。`scripts/fixtures/aws-service-catalog/` の小さな合成HTMLと、保存済みの事実データから作る合成表で検査し、AWSの再取得はしません。
- `python scripts/check_aws_service_catalog.py`：公式参照269項目、Maintenance・Sunset・Full Shutdown、未対応台帳と個別一覧との意味・件数の整合性を検証します。生成結果の完全一致検証と併用します。
- GitHub Actions **Propose AWS official service catalog refresh**：`--refresh` でJSONを保存・再描画し、生成物とクラウド文書の検証を通してからレビュー用PRを提案。mainへの直接push・自動マージはしません。

初期JSONはコミット済みの `catalog.md` と `lifecycle.md` から復元し、AWSへ再取得せず、269参照項目・Maintenance 56件／Sunset 16件／Full Shutdown 62件を移行しました。`reconstructed_from` に移行元コミットとファイルを記録しています。4つの生成Markdownは移行前とバイト単位で一致し、取得日は2026-11-14 UTCのままです。以後の再描画とSunsetの終了日経過判定にはJSONの `fetched_on` を使用し、実行日で変化させません。JSONには元HTMLがないため過去のHTMLの再解析はできず、解析不具合を直した場合の再取得は別の差分としてレビューします。

この変更は[#27](https://github.com/KoroKumagai/knowledge/issues/27)の前半です。終了日の表示追加や[#26](https://github.com/KoroKumagai/knowledge/issues/26)の語彙変更は含めず、#27はOpenを維持します。

## 未対応項目の一次分類と提供条件の検証範囲

- [open-items.md](open-items.md)に**Products側33カード、General Reference側95参照項目をすべて一次分類**。既存の237/269件や分類75/101/28/33は変更していません。
- **一次分類は仮説**です。原票の名称・機能説明・公式エンドポイント参照を根拠にした作業上の分類であり、GA・独立サービス・契約可能性の確定ではありません。
- GA・東京/大阪の提供・契約条件の**個別確認は22項目まで着手**。Aurora DSQL、Amazon Q Business、Service Quotas、Support API、WAF Classic、RTB Fabric、Nova Act、WorkSpaces Thin Client、旧Amazon Glacier（vault型）、VPC Lattice、Firehose、Private CA、Kinesis Data Streams、Amazon ML、Amazon SimpleDBに加え、第4段のSTS、Sign-In、Artifact、Dash Cart、Elemental Appliances & Software、IoT Button、Service Management Connectorの公式根拠を[別データ](availability-evidence.json)で管理しています。全128件の検証完了を主張しません。
- 各リージョンでのAWS公式データは[AWS Capabilities by Region](https://aws.amazon.com/about-aws/global-infrastructure/regional-product-services/)が優先参照先です。公式の[S3公開データ取得](https://aws.amazon.com/blogs/storage/building-automated-aws-regional-availability-checks-with-amazon-s3/)にはAWS認証・IAM権限が必要なため、このPRでは一括取得は実施していません。
- `python scripts/render_aws_open_items.py --write`で台帳再生成、`--check`で元データ・検証根拠・Markdownの全件整合性をチェックします。

## 提供条件判定の進捗と継続方法

- 公式根拠付き**22件**（第1段6件と第4段の追加7件を含む）。すべての次元が確定した数ではなく、未確認は残っています。
- **128件×7次元**について[判定台帳](availability-decisions.md)を整備。CLI/SDK等のツール、公式Full Shutdownの製品、物理端末は、根拠付きで**対象外**にできるようにしました。
- [判定規約](availability-policy.md)でGA・Preview・Maintenance等の根拠、`公式記載なし`と`未確認`の違い、契約条件（新規顧客・サポートプラン・事前契約・購入経路のみ）、検証から180日超のCI警告を明文化。料金の数値は転記しません。
- AWS SSMのサービス・リージョン公開パラメータは**GAや新規利用の根拠にせず**、読み取り専用OIDCの[手動Workflow](../../.github/workflows/probe-aws-ssm-regions.yml)で試験する方針。AWS側のRole未接続のため、実際のSSM取得は**未実施**です（[#17](https://github.com/KoroKumagai/knowledge/issues/17)）。
- 第2段～第4段は親[#11](https://github.com/KoroKumagai/knowledge/issues/11)と段階別[#14](https://github.com/KoroKumagai/knowledge/issues/14)、[#15](https://github.com/KoroKumagai/knowledge/issues/15)、[#16](https://github.com/KoroKumagai/knowledge/issues/16)で続行。

## 第1段の非地域条件の追補（2026-11-30）

公開の公式FAQ・料金・利用開始Docsで、優先6サービスの新規受付・必要サポートプラン・事前契約・購入経路を調査しました。この非地域追補時点では42判定のうち未確認は25から5へ減少（確認済み21、公式記載なし16）。この時点で残った5判定はAmazon MLとSimpleDBの東京／大阪各2判定、SimpleDBの新規受付1判定で、[#13](https://github.com/KoroKumagai/knowledge/issues/13)は継続します。

| サービス | 非地域条件の主な確認結果 |
|---|---|
| SimpleDB | FAQの開始案内・Pricingの新規顧客への言及はあるが本文更新日不明。再取得だけでは現行の受付可否を確定せず未確認を維持。FAQに事前コミットメントなしと記載 |
| VPC Lattice | 新しい登録体験では未対応の一覧に掲載され、advanced登録／高度な機能の有効化へ案内。新規受付停止とは区別 |
| Firehose | AWS登録後の開始手順と、新しい登録体験のPaid Plan対象を確認。料金ページに事前コミットメントなしと明記 |
| AWS Private CA | AWS顧客でない場合の登録手順と試用の案内を確認。試用や月次課金だけで事前契約不要とはしない |
| Kinesis Data Streams | 初回設定手順と新しい登録体験のPaid Plan対象を確認。On-demand Standardはアカウント単位の最低スループットコミットメント不要、On-demand Advantageはアカウント・AWSリージョン単位の最低スループットコミットメントあり |
| Amazon ML | 新規ユーザー受付停止を再確認。既存ユーザー向けの旧料金Docsに事前コミットメントなしと記載。SageMakerに転送される旧料金Web URLは根拠に使わない |

いずれも必要なAWS Supportプラン名・販売チャネル限定条件は調査した資料の本文で**公式記載なし**です。条件不要の断定ではありません。Paid Planはアカウントの利用プランで、有償サポート契約とは別です。Console／CLI／SDKの利用手段を購入経路の限定条件の根拠にしていません。実アカウントの登録・申込・請求テストは未実施です。

次元ごとの出典URL・調査範囲・確認日は[根拠JSON](availability-evidence.json)の `dimension_evidence` に記録しています。既存の提供段階と地域は2026-11-15の根拠を保持し、行単位の `verified_on` も維持して、部分的な追補で古い根拠の180日WARN期限を延長しません。[判定原本](availability-decisions.json)と[生成集計](availability-decisions.md)をあわせて参照してください。

その後の地域調査とFirehoseの根拠強化は、次節の地域・受付追補を参照してください。非地域追補は公開ページのみを使用し、地域表の内部API・SSMの実取得は行っていません。

## 第1段の地域・受付の追補（2026-11-30）

[#13](https://github.com/KoroKumagai/knowledge/issues/13)の残り5判定と、[#19](https://github.com/KoroKumagai/knowledge/issues/19)のFirehose東京／大阪の根拠を公開の公式Docs・FAQ・発表で調査しました。第1段42判定は**確認済み22・公式記載なし17・未確認3**です。全128件の最新集計は[判定台帳](availability-decisions.md)を参照してください。

| 対象 | 判定・根拠と限界 |
|---|---|
| Amazon ML 東京／大阪 | **未確認を維持**。[地域Docs](https://docs.aws.amazon.com/machine-learning/latest/dg/regions-and-endpoints.html)はリアルタイム予測のエンドポイントを米国東部・アイルランドの2地域に限定して列挙する一方、データセット・学習・評価・予測は任意の地域で行えると説明。機能・呼出元・リソース配置先を区別できず、東京／大阪のサービス本体の配置可否を確定しない。[General Reference](https://docs.aws.amazon.com/general/latest/gr/machinelearning.html)も2地域のエンドポイント一覧にとどまる。更新停止済みDocsの限界を記録し、資料不足を公式記載なしへ置き換えない |
| SimpleDB 東京 | **確認済み**。[FAQ](https://aws.amazon.com/simpledb/faqs/)のデータ保管場所の説明は、サービス本体の提供地域として東京を明記。[Developer Guide](https://docs.aws.amazon.com/AmazonSimpleDB/latest/DeveloperGuide/Endpoints.html)から参照される[エンドポイント一覧](https://docs.aws.amazon.com/general/latest/gr/sdb.html)は間接的な補助根拠。FAQ本文の更新日は不明で、新規顧客の受付・全機能のGAは確定しない |
| SimpleDB 大阪 | **公式記載なし**。同じFAQ・地域Docs・General Referenceと[Document History](https://docs.aws.amazon.com/AmazonSimpleDB/latest/DeveloperGuide/DocumentHistory.html)で大阪のサービス本体の提供／非提供の明示は見つからなかった。調査した公開資料内の記載有無であり、大阪の不提供とは断定しない |
| Firehose 東京 | **確認済みを維持し直接根拠を追加**。[2017-08-24の公式発表](https://aws.amazon.com/about-aws/whats-new/2017/08/amazon-kinesis-firehose-is-now-available-in-asia-pacific-tokyo-eu-frankfurt-and-us-east-ohio-regions/)がサービス本体の東京での提供開始を明記 |
| Firehose 大阪 | **確認済みを維持し直接根拠を追加**。[2021-03-08公開の日本語版大阪開設発表](https://aws.amazon.com/jp/blogs/news/aws-asia-pacific-osaka-region-now-open-to-all-with-three-azs-more-services/)が利用可能なサービスとしてAmazon Kinesis Data Firehoseを明記。英語版本文の参照展開不備を避け、実際にサービス名を確認できた日本語版を採用 |
| SimpleDB 新規受付 | **未確認を維持**。FAQ・[Getting Started](https://aws.amazon.com/simpledb/getting-started/)・[Pricing](https://aws.amazon.com/simpledb/pricing/)の開始案内に加え、Docsの更新履歴と[2026-03-16の公式エクスポート記事](https://aws.amazon.com/blogs/database/export-amazon-simpledb-domain-data-to-amazon-s3/)を確認。近年の機能追加は現行の新規受付を証明せず、受付条件の現行適用や実申込を確定できない |

Firehoseは[2024-02-09の改称発表](https://aws.amazon.com/about-aws/whats-new/2024/02/amazon-data-firehose-formerly-kinesis-data-firehose/)も照合しました。[クォータ](https://docs.aws.amazon.com/firehose/latest/dev/limits.html)や[PrivateLinkの対応地域](https://docs.aws.amazon.com/firehose/latest/dev/vpc.html)は補助根拠とし、個別機能の提供を全機能のGA・新規受付・契約可否へ一般化しません。発表・本文更新の日付と取得日（2026-11-30 UTC）は区別して記録しています。

**#13は未確認3判定が残るためOpenを維持します。** Amazon MLはサービス本体のリソース配置地域を明示する公式資料・AWSからの説明、SimpleDB新規受付は現在適用される受付条件の公式説明が必要です。#19は東京・大阪それぞれの直接根拠を追加したため、この追補の反映で完了条件を満たします。

各次元の調査結果・出典・確認日は[根拠JSON](availability-evidence.json)の `dimension_evidence` を参照してください。提供段階の古い根拠の期限を延長せず、行単位の確認日は維持しています。地域表の内部API、SSM、実アカウントでの申込・API操作は利用していません。

## 第4段の対象外・地域・提供制限の追補（2026-11-30）

[#16](https://github.com/KoroKumagai/knowledge/issues/16)の27件を固定IDで照合し、既存のツール8件・終了済み10件を維持したうえで、主な残作業の9件を7次元ずつ公開公式資料で照会しました。第4段189判定の**未確認は50から18へ減少**しました。確定値は利用可能の肯定だけを意味せず、公式記載なしは照会範囲内の結果です。最新の全体集計は[判定台帳](availability-decisions.md)を参照してください。

| 対象 | 地域・対象外の判断と残件 |
|---|---|
| AWS STS | [地域Docs](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_region-endpoints.html)・[耐障害性Docs](https://docs.aws.amazon.com/IAM/latest/UserGuide/disaster-recovery-resiliency.html)は地域ベースの認証情報発行を説明。東京／大阪を確認済みにし、グローバル対象外にはしない。グローバルURLのDNS依存の処理地域とトークン有効地域は別。その他の次元は照会資料内で公式記載なし |
| AWS Sign-In | [User Guideの地域説明](https://docs.aws.amazon.com/signin/latest/userguide/what-is-sign-in.html)が対応地域を明示的に委ねる[参照表](https://docs.aws.amazon.com/general/latest/gr/signin-service.html)と、[IAMの地域認証の動作案内](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users_sign-in.html)を合わせ、東京／大阪を確認済み。advanced登録の通常のSign-Inに限り、新しいAWS体験・Builder ID・OAuthなどを一律に含めない |
| AWS Artifact | [FAQ](https://aws.amazon.com/artifact/faq/)の全AWSアカウントのアクセス・新規登録案内を確認。一方、[ロールの地域表](https://docs.aws.amazon.com/artifact/latest/ug/using-service-linked-roles.html)はサービス全体の地域を証明しない。東京／大阪をグローバル対象外にする直接根拠が不足し、地域2判定と商用事前契約／文書のNDA等の区別の1判定を未確認で維持 |
| Amazon Dash Cart | [公式記事](https://aws.amazon.com/blogs/industries/amazon-fresh-saves-shoppers-time-and-drives-satisfaction-with-dash-cart/)でスマートカートという物理端末の性質を確認し、地域2判定の対象外を維持。旧製品URLはAWSトップへ転送され、現行の提供段階・新規販売・サポート・事前契約・購入経路の5判定は未確認 |
| AWS IoT Button | [公式Overview](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/internet-of-things-services.html)で物理ボタンと確認し、地域2判定の対象外を維持。旧製品・FAQはIoT Core Docsへ転送されるため、そのサービスや過去の販売を本製品の現行可否に使わない。非地域5判定は未確認 |
| AWS Elemental Appliances & Software | [製品ページ](https://aws.amazon.com/elemental-appliances-software/)のオンプレミス配置に限り地域対象外を維持。MediaLive Anywhereの制御・Linkの接続先は別。モデル・注文・国ごとに条件が異なり、新規受付・必須サポート・事前契約の3判定を未確認で維持。[Service Plan](https://aws.amazon.com/legal/elemental-appliances-software-service-plan/)から参照される旧製品規約は404で取得できなかった |
| Amazon WorkSpaces Thin Client | [終了Docs](https://docs.aws.amazon.com/workspaces-thin-client/latest/ug/workspacesthinclient-end-of-support.html)で2027-03-31終了予定、新規受付停止、既存顧客の条件付き注文と移行を確認。2026-03-31／2026-04-20の記述差を保持。端末の地域対象外は管理サービスの登録地域へ広げない。必須サポートプラン・事前コミットメントは照会範囲で公式記載なし |
| AWS Service Management Connector | [終了Docs](https://docs.aws.amazon.com/smc/latest/ag/smc-end-of-support.html)で2026-03-31受付停止、2027-03-31終了予定を確認。[前提条件Docs](https://docs.aws.amazon.com/smc/latest/ag/aws-prereqs.html)にSupport連携のBusiness／Enterprise等の機能別条件がある。全機能へ一括適用せず、東京／大阪はITSM製品と統合機能・依存先を特定するまで未確認 |
| 旧Amazon Glacier | [Pricing](https://aws.amazon.com/s3/glacier/pricing/)で旧vault型の2025-12-15新規受付停止と既存データの継続アクセスを再確認。[2012年の導入発表](https://aws.amazon.com/blogs/aws/amazon-glacier-offsite-archival-storage-for-one-penny-per-gb-per-month/)の東京と[大阪開設発表](https://aws.amazon.com/jp/blogs/news/aws-asia-pacific-osaka-region-now-open-to-all-with-three-azs-more-services/)を直接根拠に地域確認。エンドポイント表は補助根拠とし、S3ストレージクラスや新規利用可能へ拡張しない |

今回は**対象外（グローバル）を追加していません**。候補という分類を結論にせず、STS・Sign-Inは地域ごとの動作を確認し、Artifactは根拠不足を残しました。既存の物理端末4件の地域対象外とツール・終了済み18件の判定値も変えていません。

**#16は未確認18判定が残るためOpenを維持します。** 残件はArtifact 3、Dash Cart 5、IoT Button 5、Elemental 3、Connector 2です。端末2件は現行の公式販売／契約案内、Elementalは対象モデル・注文・設置国の契約条件、Artifactはサービス全体の地域と対象文書の契約条件、Connectorは利用する統合機能・依存先の地域根拠が必要です。残件を#14・#15へ黙って移管せず、固定IDの担当区分を維持します。

[#13](https://github.com/KoroKumagai/knowledge/issues/13)の残る3判定は新たな公式資料またはAWSからの回答待ちとし、Openのまま追加調査を保留します。以降は #27 の取得済みデータからの再描画 → #26 → #27 の日付表示 → #14 → #15 の順で進めます。#30・#33は別途扱います。

次元別の結果・出典・確認日は[根拠JSON](availability-evidence.json)に記録しています。旧来の行単位の確認日とGlacierのMaintenance照合日は維持し、再取得していない根拠の180日WARN期限を延長しません。実申込・購入・AWSアカウント操作・内部API・SSM実取得は行っていません。

## 公式Products照合の残課題

- 未対応33カード／General Reference側95項目は**一次分類済み・完全照合は継続中**。分類は[監査台帳](open-items.md)から確認し、独立製品・旧称・機能の差は公式根拠で確定します。**対応先未確定とAWS製品の不存在・利用不可は同義ではありません。**
- 掲載製品すべてのGA、プレビュー、提供リージョン、契約条件、価格を一件ずつ検証したわけではありません。
- 公式Productsが今後改称・増減した場合は取得データを差分レビューし、[明示的な対応マップ](products-mapping.json)と根拠を更新してください。

## 次の段階

- **公式Productsのservice区分237カードとGeneral Reference269項目との全件取得・差分化は完了。** 未対応33カードおよびGeneral Reference側95項目について、製品群・独立サービス・旧製品の単位を追加確認する。
- 公式参照項目のうち独立サービス・機能・旧製品を区別し、横断表と個別一覧の分類漏れをなくす。
- 主要サービスの地域、GA、価格、契約条件を別途確認する。
