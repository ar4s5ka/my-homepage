# あらすかのほめぱげ

Astroで作成した個人ホームページです。自己紹介、記事、リンク集、東京駅付近の天気に合わせたASCIIアートを掲載しています。

公開サイト：https://my-homepage-rose-nine.vercel.app/

## 東京駅付近のASCII天気

Open-Meteoの天気を取得し、晴れの昼は太陽、晴れの夜は月・星、曇り・霧は雲、雨・雷雨は雨、雪は雪だるまを表示します。
昼夜はAPIの日の出・日の入り時刻と現在時刻で判定します。夜空は `references/ascii_night.py`、曇りと雪もそれぞれのPythonをブラウザ用に移植しています。

## ローカルで表示

Node.js 22.12.0以上とnpmが必要です。このREADMEと同じディレクトリで実行します。天気表示にAPIキー・会員登録・Pythonの起動は不要です。

```powershell
npm install
npm run dev
```

ブラウザで `http://localhost:4321`（またはターミナルに表示されたURL）を開きます。
画面は10分ごとに `/api/weather` を読み直します。日時は日本時間で表示し、天気データの有効時刻も別に表示します。
2時間以上古いデータや取得できない場合は、その状態を表示し、現在の天気としてアートを表示しません。

`current` はモデルに基づく天気情報です。表示時刻はデータの有効時刻であり、取得した瞬間や観測所の実測時刻とは限りません。

## Vercelで公開

1. VercelでGitリポジトリをインポートします。`package.json` のある `my-homepage` をプロジェクトのルートに選び、Framework Presetは **Astro** を指定します。
2. デプロイします。天気API用の環境変数は不要です。公開済みのサイトを更新するときは、変更を反映したデプロイを行います。

サイトは静的に配信し、`/api/weather` だけVercel Functionで実行します。アクセス時にOpen-Meteoから取得し、成功時はVercel CDNで10分キャッシュします。
同じサーバーインスタンスでは同時リクエストをまとめ、取得結果やエラーを10分間再利用して連続アクセスを抑えます。エラーはCDNにはキャッシュしません。
キャッシュ期限後のアクセスで更新するため、Pythonの常時起動やCron、天気のための再ビルドは不要です。
Vercelアダプターがビルドと配信設定を生成します。Output DirectoryなどはAstroの自動設定を使ってください。
参考：[AstroのVercelアダプター](https://docs.astro.build/en/guides/integrations-guide/vercel/)、[Vercelのキャッシュ](https://vercel.com/docs/caching/cache-control-headers)。

## 出典と利用条件

天気の横にOpen-Meteoへのリンク、CC BY 4.0へのリンク、天気コードを日本語・ASCIIアートに変換した旨を表示しています。APIのJSONにも出典・ライセンス・加工内容を含めています。
データの提供元によるサイトの推奨・公認を示すものではありません。

無料APIは広告・課金のない非商用サイトで利用します。上限は毎分600回・毎時5,000回・毎日10,000回・毎月300,000回です。
CDNやインスタンス内のキャッシュは、全リージョン・全インスタンスを合計した上限の保証にはなりません。共有IPによりVercelでは早めに制限される場合があります。429時は取得を控え、天気が取得できない旨を表示します。
アクセス増加時は両サービスの利用量を確認してください。広告・課金・事業宣伝を始める場合はOpen-MeteoとVercelのプランを再確認します。
規約への適合や利用上限をコードだけで無条件に保証するものではありません。

確認日：2026-12-27。参考：[Open-Meteoの利用条件](https://open-meteo.com/en/terms)、[ライセンス](https://open-meteo.com/en/licence)、[Vercel Hobby](https://vercel.com/docs/plans/hobby)、[Fair Use](https://vercel.com/docs/limits/fair-use-guidelines)。

### 利用量の確認

Vercelの管理画面で次の項目を確認します。

| 確認するもの | 場所 |
| :--- | :--- |
| 配信リクエスト・通信量などのVercel利用量 | Usage |
| サイトからOpen-Meteoを呼び出した回数 | プロジェクトのObservability → External APIs → `api.open-meteo.com` |

期間を選んで確認してください。サイトの表示回数と天気の取得回数は、キャッシュのため一致しません。External APIsの回数は、このサイトからのリクエストを確認するもので、共有IP全体の残り枠ではありません。
参考：[Vercel Observability](https://vercel.com/docs/observability/insights)。

## 主な構成

```text
/
├── public/                      # 画像・アイコンなど
├── references/                  # ASCIIアートの元となるPythonコード
├── src/
│   ├── components/              # 天気アートや共通UI
│   ├── data/                    # 記事・プロフィール・リンクのデータ
│   ├── layouts/                 # ページ共通レイアウト
│   ├── pages/                   # Home・About・Blog
│   │   └── api/weather.ts       # ブラウザ向けの天気API
│   └── server/openmeteo.ts      # Open-Meteoからの取得・キャッシュ
├── tests/                       # 天気判定・描画・APIのテスト
├── astro.config.mjs             # Astro・Vercelアダプターの設定
└── package.json
```

`references/` はアートの参考資料です。Webサイトでは `src/components/ascii*.ts` に移植したコードを使います。

## コマンド

このREADMEと同じディレクトリで実行します。

| コマンド | 内容 |
| :--- | :--- |
| `npm install` | 依存パッケージをインストール |
| `npm run dev` | ローカルの開発サーバーを起動 |
| `npm run build` | Vercel向けの静的ページとFunctionをビルド |
| `npm test` | 天気の切り替え、ASCII描画、APIの応答・キャッシュをテスト |

## 参考

- [Astro公式ドキュメント](https://docs.astro.build/)
- [Open-Meteoの天気API・WMOコード](https://open-meteo.com/en/docs)
