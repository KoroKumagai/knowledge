# AWS未対応128項目：判定規約とSSMリージョン取得PoC

## 適用範囲

[親Issue #11](https://github.com/KoroKumagai/knowledge/issues/11) の完了とは、「128件すべてがGAである」ではなく、**各次元で確認済み／公式記載なし／対象外／未確認を判定し、未確認を残作業として明示すること**です。

判定原票は [availability-decisions.json](availability-decisions.json)、確認事実は [availability-evidence.json](availability-evidence.json)、再生成結果は [availability-decisions.md](availability-decisions.md)。

- **確認済み**：公式一次資料が条件を明示（受付停止も確認済み）。根拠URL・検証日・適用範囲を必須
- **公式記載なし**：照会したAWS公式資料の範囲を記録し「不提供」にはしない。根拠を伴う
- **対象外（ツール）**：CLI、SDK、Corretto、Kiro等にはクラウドリージョンの概念がない
- **対象外（グローバル）**：公式資料でグローバルと確認した製品に限る。リージョン固有のAPI例外は分離する
- **対象外（物理端末）**：東京/大阪のAWSリージョンではなく製品の販売国・対象ユーザーを確認する
- **対象外（終了済み）**：Full Shutdown公式台帳のサービス本体のみ。機能単位の終了を親へ伝播しない
- **未確認**：未調査・認証待ち・資料矛盾など。**利用不可という意味ではない**

対象の7次元：提供段階、東京、大阪、新規顧客受付、必要サポートプラン、事前契約／コミットメント、購入経路制限。

**Preview**は、AWS公式製品ページのPreview記載、What's NewでのPreview告知、または公式開発者ガイドのPreviewバナーで判定。対象の機能／地域／版と日時を明記します。ライフサイクルの3表にないことだけではPreviewを否定しません。

料金の単価や月額はコピーペーストせず、[availability-evidence.json](availability-evidence.json)の`pricing_url`へリンク。最低従量課金の存在だけから事前契約／コミットメントを推定しません。一方、公式資料が最低利用量へのコミットメントの有無を明示している場合は、個別の書面契約に限らず `commitment` 次元で判定します。Kinesis Data Streamsでは、[公式FAQ](https://aws.amazon.com/kinesis/data-streams/faqs/)がOn-demand Standardのアカウント単位の最低スループットコミットメント不要と、On-demand Advantageのアカウント・AWSリージョン単位の最低スループットコミットメントありを明記しています（2026-11-30確認）。容量モードごとの適用範囲を保持し、料金の数値や最低利用期間は転載せず出典を参照します。

## 地域の対象外と例外（第4段、2026-11-30）

地域根拠は[親Issueの方針b](https://github.com/KoroKumagai/knowledge/issues/11#issuecomment-7277922570)に従い、公開されている公式Docs・FAQ・発表で直接根拠を探します。Capabilities by Regionの内部APIは根拠に使いません。地域対象外を他の5次元へ一括適用せず、直接根拠が不足する場合は未確認と理由を残します。

- **STS**：[地域・有効化Docs](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_region-endpoints.html)と[耐障害性Docs](https://docs.aws.amazon.com/IAM/latest/UserGuide/disaster-recovery-resiliency.html)に従い、地域ベースの認証情報発行を判定します。グローバルURL、DNSに応じた処理地域、トークンの有効地域は別で、東京／大阪をグローバル対象外にしません。
- **Sign-In**：[User Guideの地域説明](https://docs.aws.amazon.com/signin/latest/userguide/what-is-sign-in.html)と地域認証の動作案内を合わせて確認します。advanced登録の通常のSign-In、新しいAWS体験、Builder ID、OAuth等の条件を分け、対応地域を一律に適用しません。
- **Artifact**：[サービスリンクロールの地域表](https://docs.aws.amazon.com/artifact/latest/ug/using-service-linked-roles.html)の非対応は、サービス全体の非対応を意味しません。全AWSアカウントからのアクセスも、配置地域が存在しないことの証明には使いません。今回の資料では全体のグローバル対象外を確定せず、地域は未確認を維持します。
- **物理端末・オンプレミス製品**：端末自体の配置と販売国、管理サービスの登録地域、接続先クラウドサービスの地域条件は別にします。Thin Clientの端末地域の対象外は管理サービスへ、Elementalのオンプレミス配置の対象外はMediaLive Anywhereの制御やLinkの接続先へ広げません。
- **終了予定・受付停止**：終了予定日が未来の製品、Maintenanceの旧vault型は終了済みにしません。関連サービスの終了、製品URLの転送、過去の販売記事だけで製品本体の終了を推定しません。

## 再確認の期限

判定済み項目の`verified_on`（YYYY-MM-DD）から**180日超**で`scripts/check_aws_audit_decisions.py`がWARN。最初は**CIを落とさず**レビューの再確認対象にします。すべて未確認の行に形式上の検証日を付けて完了扱いにはしません。

**一部の次元だけを追補する場合:** 根拠JSONの `dimension_evidence` に、対象次元ごとの `status`・`finding`（確認結果と調査範囲）・`sources`・`verified_on` を記録します。判定原本の値との一致、両JSONの出典一覧への収録、未来日でないことを検証します。未再確認の次元を含む行単位の確認日は、古い根拠の期限を延長しないよう維持します。`review_date` は台帳の集計基準日で、全根拠を一括して再確認した日ではありません。

```bash
python scripts/check_aws_audit_decisions.py --check
python scripts/check_aws_audit_decisions.py --as-of 2027-06-01
python scripts/probe_aws_ssm_regions.py --self-test
```

## SSM公開パラメータ利用の判定

**決定：採用候補として、AWS OIDC経由の読み取り専用PoCを先行。**

AWS公式は、`/aws/service/global-infrastructure/services/<service-id>/regions`でリージョン候補を提供します。ただし、この結果があっても**製品GA・機能GA・新規顧客受付・契約可能性を証明しません**。不明なID・空のリストから「非提供」を推論しません。

- 公式資料：[SSMパラメータ一覧](https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-public-parameters-global-infrastructure.html) / [必要IAM権限](https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-setting-up.html)
- 対象は第1段のVPC Lattice / Firehose / Private CA / Kinesis / ML / SimpleDBの6項目。IDは推定候補としてコード内に登録し、取得前にSSMの公式サービス名一覧と照合。
- **取得元リージョンはus-east-1**。このSSMパスは任意リージョンから利用できるとは限りません。
- `NextToken`で全ページ取得。結果は`aws-ssm-region-probe.json`としてGitHub Actionsの**Artifactに30日保存**し、mainの監査表は自動上書きしません。
- [手動Workflow](../../.github/workflows/probe-aws-ssm-regions.yml)：`AWS_AUDIT_ROLE_ARN`と`AWS_AUDIT_ACCOUNT_ID`がGitHub Repository Variablesに設定され、保護された`aws-audit` Environmentを通過した場合のみ実行。どちらか未設定ならSKIP。
- 公式リージョン名とAWS CLI/SDKのservice IDが常に一致するわけではありません。サービス識別子の対応を確認してから適用します。

### 必要なAWS側設定（接続前は実行しない）

1. GitHub OIDC Provider `token.actions.githubusercontent.com`をAWS IAMに作成（`aud=sts.amazonaws.com`）。
2. GitHub Environment `aws-audit`を作成し、**required reviewers** と **deployment branches = mainのみ**を設定する。Workflow側も`environment: aws-audit`を指定する。
3. `KoroKumagai/knowledge`の`aws-audit` Environmentだけを許可する信頼ポリシーで読取専用Roleを作成。Environmentを使う標準OIDC subjectは`repo:KoroKumagai/knowledge:environment:aws-audit`。ただしorganization/repository IDベースのsubject customizationを有効化している場合は形式が変わるため、GitHub側の実設定を確認してからIAM条件を確定し、作成時期だけから形式を推定しない。
4. ロールの許可は`ssm:GetParametersByPath`と`/aws/service/global-infrastructure/services`以下への読み取りのみ（Public ParameterのARN表現と対応IAMロールを検証する）。`ssm:PutParameter`や、他の顧客パラメータの読み出し権限は**付けない**。
5. Actions `Settings → Secrets and variables → Actions → Variables`で`AWS_AUDIT_ROLE_ARN`とAWSアカウントIDの`AWS_AUDIT_ACCOUNT_ID`を登録。`configure-aws-credentials`の`allowed-account-ids`でも接続先を固定する。IAMアクセスキーは保存しない。

信頼ポリシー例（標準のEnvironment subjectを使う場合。subject customizationを有効化している場合はGitHubの実設定に合わせる）：

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Federated": "arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"},
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {"StringEquals": {
      "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
      "token.actions.githubusercontent.com:sub": "repo:KoroKumagai/knowledge:environment:aws-audit"
    }}
  }]
}
```

**本PRではAWSアカウント／IAMロールを操作しておらず、実際のSSM結果は未取得です。** 初回OIDC実行、IAMアクセス境界と公式データの照合は [Issue #17](https://github.com/KoroKumagai/knowledge/issues/17)で追跡してください。
