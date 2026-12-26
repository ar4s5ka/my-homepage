# Astro Starter Kit: Minimal

## 東京駅付近のASCII天気

Open-Meteoの天気を取得し、晴れの昼は太陽、晴れの夜は月・星、曇り・霧は雲、雨・雷雨は雨、雪は雪だるまを表示します。
昼夜はAPIの日の出・日の入り時刻と現在時刻で判定します。夜空は `references/ascii_night.py`、曇りと雪もそれぞれのPythonをブラウザ用に移植しています。

### ローカルで表示

PowerShellで実行します。APIキー・会員登録・Pythonの起動は不要です。

```powershell
cd C:\Users\xnoda\Documents\dev\my-homepage
npm run dev
```

ブラウザで `http://localhost:4321`（またはターミナルに表示されたURL）を開きます。
画面は10分ごとに `/api/weather` を読み直します。日時は日本時間で表示し、天気データの有効時刻も別に表示します。
2時間以上古いデータや取得できない場合は、その状態を表示し、現在の天気としてアートを表示しません。

`current` はモデルに基づく天気情報です。表示時刻はデータの有効時刻であり、取得した瞬間や観測所の実測時刻とは限りません。

### Vercelで公開

1. VercelでGitリポジトリをインポートします。`package.json` のある `my-homepage` をプロジェクトのルートに選び、Framework Presetは **Astro** を指定します。
2. デプロイします。天気API用の環境変数は不要です。OpenWeather版を公開済みの場合は今回のコードで再デプロイしてください。

サイトは静的に配信し、`/api/weather` だけVercel Functionで実行します。アクセス時にOpen-Meteoから取得し、成功時はVercel CDNで10分キャッシュします。
同じサーバーインスタンスでは同時リクエストをまとめ、取得結果やエラーを10分間再利用して連続アクセスを抑えます。エラーはCDNにはキャッシュしません。
キャッシュ期限後のアクセスで更新するため、Pythonの常時起動やCron、天気のための再ビルドは不要です。
Vercelアダプターがビルドと配信設定を生成します。Output DirectoryなどはAstroの自動設定を使ってください。
参考：[AstroのVercelアダプター](https://docs.astro.build/en/guides/integrations-guide/vercel/)、[Vercelのキャッシュ](https://vercel.com/docs/caching/cache-control-headers)。

### 出典と利用条件

天気の横にOpen-Meteoへのリンク、CC BY 4.0へのリンク、天気コードを日本語・ASCIIアートに変換した旨を表示しています。APIのJSONにも出典・ライセンス・加工内容を含めています。
データの提供元によるサイトの推奨・公認を示すものではありません。

無料APIは広告・課金のない非商用サイトで利用します。上限は毎分600回・毎時5,000回・毎日10,000回・毎月300,000回です。
CDNやインスタンス内のキャッシュは、全リージョン・全インスタンスを合計した上限の保証にはなりません。共有IPによりVercelでは早めに制限される場合があります。429時は取得を控え、天気が取得できない旨を表示します。
アクセス増加時は両サービスの利用量を確認してください。広告・課金・事業宣伝を始める場合はOpen-MeteoとVercelのプランを再確認します。
規約への適合や利用上限をコードだけで無条件に保証するものではありません。

確認日：2026-12-27。参考：[Open-Meteoの利用条件](https://open-meteo.com/en/terms)、[ライセンス](https://open-meteo.com/en/licence)、[Vercel Hobby](https://vercel.com/docs/plans/hobby)、[Fair Use](https://vercel.com/docs/limits/fair-use-guidelines)。

### Pythonの取得スクリプト

`API/openweather.py` は以前のOpenWeather版の練習用スクリプトとして残しています。Webサイトからは使用しません。単独実行には `requests` と `OPENWEATHER_API_KEY` が必要です。
実行すると `public/weather.json` を生成しますが、ホームページは `/api/weather` を使うため、このファイルや `--watch` の起動は不要です。

切り替え・描画のテストは `npm test`、Pythonの通信と保存のテストは `..\.venv\Scripts\python.exe tests/test_openweather.py` で実行できます。
APIの仕様：[Open-Meteoの天気API・WMOコード](https://open-meteo.com/en/docs)。

```sh
npm create astro@latest -- --template minimal
```

> 🧑‍🚀 **Seasoned astronaut?** Delete this file. Have fun!

## 🚀 Project Structure

Inside of your Astro project, you'll see the following folders and files:

```text
/
├── public/
├── src/
│   └── pages/
│       └── index.astro
└── package.json
```

Astro looks for `.astro` or `.md` files in the `src/pages/` directory. Each page is exposed as a route based on its file name.

There's nothing special about `src/components/`, but that's where we like to put any Astro/React/Vue/Svelte/Preact components.

Any static assets, like images, can be placed in the `public/` directory.

## 🧞 Commands

All commands are run from the root of the project, from a terminal:

| Command                   | Action                                           |
| :------------------------ | :----------------------------------------------- |
| `npm install`             | Installs dependencies                            |
| `npm run dev`             | Starts local dev server at `localhost:4321`      |
| `npm run build`           | Build your production site to `./dist/`          |
| `npm run preview`         | Preview your build locally, before deploying     |
| `npm run astro ...`       | Run CLI commands like `astro add`, `astro check` |
| `npm run astro -- --help` | Get help using the Astro CLI                     |

## 👀 Want to learn more?

Feel free to check [our documentation](https://docs.astro.build) or jump into our [Discord server](https://astro.build/chat).
