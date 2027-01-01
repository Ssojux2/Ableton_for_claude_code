# Ableton for Claude Code

[English](README.md) | [한국어](README.ko.md) | **日本語**

Claude Code から Ableton Live 12 を操作するための Claude Code プラグイン(`ableton-cc`)です。やりたいことを文章で伝えると、Claude が Live セットにクリップを作り、デバイスを読み込み、レベルを調整し、曲を配置します。

公式の Live API だけを使います。UI の自動操作や `.als` ファイルの編集は行いません。

個人プロジェクトです。Ableton および Anthropic とは関係ありません。

## デモ

https://github.com/user-attachments/assets/8f1f248d-1953-4478-8940-0c5f51e7a64c

動画には音があり、長さは 45 秒です。音楽はループを再生する 0:19 ごろから始まります。上にプレーヤーが表示されない場合は、同じ動画の [assets/demo.mp4](assets/demo.mp4) をダウンロードしてください。

動画では、Claude Code が新しい Live セットに短いハウスのループを作ります。

1. テンポを 124 BPM にします。
2. ドラム、ベース、コードの MIDI クリップを書きます。
3. Live のライブラリからドラムキット、ベース、オルガンを読み込みます。
4. レベルを決め、コードにローカットをかけ、リバーブとディレイのセンドを設定します。
5. ループを再生してメーターを読み、コードを下げてからもう一度測ります。

ステップ間の待ち時間はカットしています。音は Live の出力を画面と一緒に録音したものです。動画の左側のパネルは後から加えたもので、Live のブラウザを隠しています。

## プラグインの構成

| 構成 | 役割 |
|---|---|
| Remote Script `ClaudeBridge` | Live の中で動き、リクエストを受け取ります。接続は 127.0.0.1 からのみ受け付け、トークンを確認します。 |
| MCP サーバー `ableton` | Claude Code と `ClaudeBridge` をつなぎます。ツールは 56 個です。 |
| スキル 8 個 | 作業手順と音楽の知識です。ビートスケッチ、ミックスチェック、曲の配置、作曲、サウンドデザイン、デバイスガイド、ミキシング、セットアップを扱います。 |
| エージェント 1 個 | `session-auditor` がセットを読み取り、状態を報告します。読み取りツールだけを使います。 |
| hook 1 個 | ツールが何かを削除したり Live API を直接呼び出したりする前に確認を求めます。 |
| Max for Live デバイス | `AV Render` と `AV Send`(音に反応する映像)、`Claude Panel`(Live 内のチャットパネル、ビルドが必要)。任意です。 |

## 必要なもの

- macOS。Windows には対応していません。
- Ableton Live 12 Suite。12.4.6 で開発し、12.4.7 で確認しました。
- 既定の場所(`~/Music/Ableton/User Library`)にある User Library
- `uv`。MCP サーバーの起動に使います。
- Claude Code。2.1.358 で確認しました。確認用 hook が失敗したときにツール呼び出しを止める機能は 2.1.295 以降で動作します。
- Anthropic API キーは不要です。プラグインは Claude Code の中で動き、Claude Code のログインをそのまま使います。任意のデバイスである Claude Panel だけが、自分の API キーを使います。
- `git`。推奨のインストール方法で使います。

## インストール

手順は 4 つです。手順 1、2、4 はターミナルまたは Claude Code で行います。手順 3 は Live で自分で行います。

### 手順 1. Claude Code にプラグインを追加する

2 つの方法のどちらかを選びます。同時に使うのは片方だけにしてください。どちらも `ableton-cc` という名前でマーケットプレイスを登録します。

**A. リポジトリをクローンしてインストール(推奨)**

```
git clone https://github.com/Ssojux2/Ableton_for_claude_code.git
claude plugin marketplace add ./Ableton_for_claude_code
claude plugin install ableton-cc@ableton-cc
```

3 つのコマンドは同じフォルダーで実行します。この README で `./Ableton_for_claude_code` を含むコマンドは、すべてそのフォルダーを基準に書いています。別のフォルダーで実行する場合は、その部分をクローンしたフォルダーのパスに置き換えます。パスは `/`、`./`、`../`、`~/` のいずれかで始める必要があります。フォルダー名だけではパスとして認識されません。

Claude Code はクローンしたフォルダーからプラグインを読み込みます。インストール後にフォルダーを移動したり削除したりしないでください。

**B. GitHub から直接インストール(手早い方法)**

```
claude plugin marketplace add Ssojux2/Ableton_for_claude_code
claude plugin install ableton-cc@ableton-cc
```

Claude Code がプラグインを自身のキャッシュフォルダー(`~/.claude/plugins/cache/`)にコピーします。`CLAUDE_CONFIG_DIR` で Claude Code の設定フォルダーを別の場所にしている場合は、方法 A でインストールしてください。

2 つの方法の違いは次のとおりです。

| | A. クローンしてインストール | B. GitHub から直接インストール |
|---|---|---|
| Claude Code がプラグインを読み込む場所 | クローンしたフォルダー | Claude Code のキャッシュフォルダー |
| Live の Remote Script | クローンしたフォルダーへの symlink | コピー |
| 新しいバージョンの取得 | `git pull` | プラグインの更新コマンドのあと、setup を再実行 |
| 自分のライブラリでカタログを作り直す | できます | 現実的ではありません |
| Claude Panel のビルド | できます | できません |

インストールせずに 1 つのセッションだけで試す場合は、リポジトリをクローンしてから、Claude Code を次のように起動します。

```
claude --plugin-dir ./Ableton_for_claude_code
```

### 手順 2. Live に Remote Script をインストールする

任意のフォルダーで Claude Code を起動し、セッションで次のコマンドを実行します。

```
/ableton-cc:setup
```

Claude がインストールスクリプトの実行許可を求めます。スクリプトは次のことを行います。

- `ClaudeBridge` を `~/Music/Ableton/User Library/Remote Scripts/` に置きます。
- Max for Live デバイスを `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/` にコピーします。`Claude Panel` は、エージェントをビルドしたあとにだけコピーします。
- トークンを `~/.config/ableton-cc/token` に作成します。Remote Script と MCP サーバーの両方がこれを読みます。
- `uv` で MCP サーバーの Python 環境を準備します。

リポジトリをクローンした場合は、スクリプトを自分で実行することもできます。

```
bash ./Ableton_for_claude_code/scripts/install.sh
```

### 手順 3. Live で ClaudeBridge を有効にする

自分で行います。Claude が代わりに行うことはできません。

1. Live を再起動します。Live は起動時にだけ Remote Script の一覧を読み込みます。
2. Settings > Link, Tempo & MIDI を開きます。Control Surface で `ClaudeBridge` を選びます。Input と Output は None のままにします。
3. セットを開きます。最初は空のセットを使ってください。

### 手順 4. 接続を確認する

Claude Code に「Ableton の接続状態を確認して」のように頼みます。Claude が `bridge_status` ツールを呼び出し、bridge が応答するかどうかを伝えます。

失敗した場合は[トラブルシューティング](#トラブルシューティング)を参照してください。

## 使い方

やりたいことを文章で頼みます。

- 「90 BPM のローファイなビートを 8 小節スケッチして」
- 「ミックスをチェックして」
- 「verse 8 小節、chorus 8 小節で Arrangement に並べて」
- 「新しいトラックに Rhodes を読み込んで、C マイナーの ii-V-I を入れて」
- 「このセットには何が入っている?」

スキルは名前で直接呼び出すこともできます。

| スキル | 内容 |
|---|---|
| `/ableton-cc:beat-sketch` | 1 行のアイデアを Session のループにします |
| `/ableton-cc:mix-check` | 再生中にメーターを測り、バランスを直します |
| `/ableton-cc:arrange-song` | Session のクリップを曲の構成として Arrangement に配置します |
| `/ableton-cc:ableton-compose` | コード、ドラム、ベース、メロディーを作る手順とジャンル別テンプレート |
| `/ableton-cc:ableton-sound-design` | 音源とエフェクトを読み込み、音を作り込む手順 |
| `/ableton-cc:ableton-instruments` | 内蔵の音源・オーディオエフェクト・MIDI エフェクトごとに、どのパラメーターが何をするかをまとめたガイド |
| `/ableton-cc:ableton-mix` | ゲイン、EQ、コンプレッサーの扱い方のガイド |
| `/ableton-cc:setup` | Remote Script をインストールし、トークンを作成します |

`setup` は自分で呼び出したときだけ実行されます。

エージェント `ableton-cc:session-auditor` は、セットの構成、レベル、デバイスをまとめて報告します。読み取りツールだけを使います。

スキルは韓国語で書かれています。Claude はスキルを読み、通常はユーザーが書いた言語で答えます。

### Undo

書き込みリクエスト 1 回が Live の undo 1 段階です。複数の変更をまとめた `batch` も 1 段階です。`load_browser_item`、`duplicate_track`、`duplicate_scene` は `batch` の中でも別の段階になります。作業を元に戻すには Cmd+Z を何回押せばよいかを Claude が伝えます。

### できないこと

Live API に方法がありません。Live で自分で行ってください。

- セットの保存、オーディオの書き出し、トラックの freeze、トラックのグループ化
- ドラムパッドへのサンプルの読み込み
- オートメーションの録音、Arrangement のクリップエンベロープの編集。オートメーションは Session のクリップエンベロープにだけ書き込みます。

## 権限

次の 7 個のツールは、実行前に hook が確認を求めます。

- 削除するツール 5 個: `delete_track`、`delete_scene`、`delete_clip`、`delete_device`、`remove_notes`
- Live API を直接呼び出すツール 2 個: `lom_set`、`lom_call`

読み取りツール 16 個は、確認なしで実行させることができます。`~/.claude/settings.json` に次の内容を入れます。このファイルにすでに `permissions` がある場合は、`allow` のリストに名前だけを追加します。

```json
{
  "permissions": {
    "allow": [
      "mcp__plugin_ableton-cc_ableton__bridge_status",
      "mcp__plugin_ableton-cc_ableton__get_session_overview",
      "mcp__plugin_ableton-cc_ableton__get_session_state",
      "mcp__plugin_ableton-cc_ableton__get_track",
      "mcp__plugin_ableton-cc_ableton__get_clip",
      "mcp__plugin_ableton-cc_ableton__get_notes",
      "mcp__plugin_ableton-cc_ableton__get_device",
      "mcp__plugin_ableton-cc_ableton__get_mixer_snapshot",
      "mcp__plugin_ableton-cc_ableton__get_meters",
      "mcp__plugin_ableton-cc_ableton__get_track_routing",
      "mcp__plugin_ableton-cc_ableton__get_automation",
      "mcp__plugin_ableton-cc_ableton__device_catalog",
      "mcp__plugin_ableton-cc_ableton__browser_search",
      "mcp__plugin_ableton-cc_ableton__lom_get",
      "mcp__plugin_ableton-cc_ableton__lom_describe",
      "mcp__plugin_ableton-cc_ableton__lom_children"
    ]
  }
}
```

MCP サーバー全体は許可しないでください。全体を許可すると、書き込みツールまで確認なしで実行されます。

## 自分のライブラリで検索する

`browser_search` は Live のブラウザーのインデックスから探します。リポジトリに入っている `catalog/browser_index.json` は、Live 12.4.17 Suite から作ったものです(8,547 件)。User Library とプラグインは除いてあります。そのため、あなたのライブラリの内容は含まれず、インストールしていない標準コンテンツが出てくることがあります。

自分のライブラリのインデックスを作るには、インストール方法 A を使います。ClaudeBridge を有効にした状態で Live を開き、次を実行します。

```
cd ./Ableton_for_claude_code
uv run --python 3.11 scripts/build_browser_index.py
```

スクリプトは Live のブラウザーを読み取るだけです。結果はリポジトリの外の `~/.config/ableton-cc/browser_index.json` に書き込みます。このファイルがあれば、MCP サーバーはそちらを先に読み込みます。

`catalog/devices.json` には Live 内蔵デバイスのパラメーターが入っています。Live のバージョンによってデバイスが違わない限り、作り直す必要はありません。

## アップデート

**A. クローンしてインストールした場合**

```
cd ./Ableton_for_claude_code
git pull
```

次の Claude Code セッションから反映されます。開いているセッションでは `/reload-plugins` を実行します。Remote Script が変わった場合は、Live で新しいセットを開きます。`remote_script/ClaudeBridge/config.py` が変わった場合は、Live を再起動します。Claude Panel を使っている場合は、デバイスの `Update` ボタンが同じことを行い、パネルのビルドとインストールもやり直します。詳しくは `docs/panel-setup.md` の 4 節(韓国語)にあります。

2027-01-01 に `main` の履歴を書き直しました。それより前にクローンしたリポジトリでは、`git pull` が "divergent branches" で止まります。その場合は `git fetch origin` を実行し、続けて `git reset --hard origin/main` を実行します。ローカルでコミットまたは変更した内容は失われます。

**B. GitHub から直接インストールした場合**

```
claude plugin marketplace update ableton-cc
claude plugin update ableton-cc@ableton-cc
```

そのあと `/ableton-cc:setup` をもう一度実行します。これで Live にある Remote Script のコピーが置き換わります。この方法では、プラグインのバージョン番号が上がったときにだけ新しいバージョンを受け取ります。

## 任意のデバイス

**AV Render と AV Send。** setup が Live のブラウザーの User Library > Presets > Audio Effects > Max Audio Effect にコピーします。`AV Render` は Main トラックに、`AV Send` は映像に出したいトラックに置きます。確認の手順は `docs/av-setup.md` にあります。

**Claude Panel。** Live 内のチャットパネルです。任意です。Live の外の Claude Code でも同じツールをすべて使えます。パネルは Node.js でビルドする必要があります。そのため、インストール方法 A でのみ使えます。パネルは自分の Anthropic API キーで動作し、料金はそのキーに請求されます。キーはパネルのチャットウィンドウの `API 키` ボタンから入力します。キーは macOS のキーチェーンに保存されます。手順は `docs/panel-setup.md` にあります。

インストール方法 B で setup を実行したことがあり、パネルを使いたい場合は、次の順序で方法 A に移行します。

1. `claude plugin uninstall ableton-cc@ableton-cc` と `claude plugin marketplace remove ableton-cc` を実行し、そのあと方法 A の 3 つのコマンドを実行します。
2. `~/.config/ableton-cc/env` から `ABLETON_CC_ROOT=` で始まる行を削除します。ほかの行はそのままにします。パネルはこの行からリポジトリの場所を見つけます。
3. コピーでインストールされたフォルダー `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge` を削除します。
4. 手順 2 のインストールスクリプト(クローンしたフォルダーの `scripts/install.sh`)を実行します。

## トラブルシューティング

**Claude Code に `ableton` のツールが表示されない。** `/mcp` を実行し、`plugin:ableton-cc:ableton` を再接続します。初回は `uv` が依存パッケージをダウンロードするため、サーバーの起動が遅くなることがあります。`uv --version` で `uv` がインストールされているか確認します。

**`bridge_status` が接続エラーを返す。** 次を順に確認します。

1. Live が起動していて、セットが開いている。
2. Control Surface で `ClaudeBridge` を選んでいる(手順 3)。
3. setup を実行したあとに Live を再起動した。
4. Live のログにスクリプトが起動した記録がある。インストール方法 A では次のように確認します。

```
grep -n ClaudeBridge "$(bash ./Ableton_for_claude_code/scripts/live_log.sh)" | tail -5
```

**Control Surface の一覧に `ClaudeBridge` がない。** Live が Remote Script を見つけられていません。`~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge` があるか確認し、Live を再起動します。User Library が別の場所にある場合、インストールスクリプトはそれを見つけられません。`remote_script/ClaudeBridge` フォルダーを User Library の `Remote Scripts` に手動でコピーすれば動くと思われますが、確認していません。

**Live をアップデートしたあと動かなくなった。** Live は設定をバージョンごとに保存します。Control Surface で `ClaudeBridge` を選び直します。

**setup が `error: ... already exists and is not a symlink` を出す。** 以前コピーでインストールした `ClaudeBridge` が残っています。そのフォルダーを削除するか、スクリプトに `--copy` を付けて実行します。

**ツールとスキルがすべて 2 つずつ表示される。** プラグインをインストールしたまま、クローンしたリポジトリ自体をプロジェクトとして開くと起こることがあります。プロジェクトが同じサーバーとスキルを読み込むためです。そのフォルダーでプラグインを無効にします。

```
claude plugin disable ableton-cc@ableton-cc --scope local
```

## アンインストール

インストール方法 A では、先に Live に入れたファイルを削除し、そのあとプラグインを削除します。

```
bash ./Ableton_for_claude_code/scripts/install.sh --uninstall
claude plugin uninstall ableton-cc@ableton-cc
claude plugin marketplace remove ableton-cc
```

インストール方法 B では、後ろの 2 つのコマンドを実行します。そのあと、`~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge` と `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/` のデバイスを手動で削除します。

`~/.config/ableton-cc/` のトークンは残ります。不要であれば、そのフォルダーを削除してください。

## プラグインに含まれないもの

- Claude Panel のエージェントバンドル `m4l/ClaudePanel/dist/agent.js`。自分でビルドします。
- 開発用エージェント `fable-planner` と `fable-escalation`
- プロジェクト設定のモデルと `permissions`。プラグインはモデルを指定しません。
- `CLAUDE.md` のルール。主なルールは MCP サーバーの案内文を通じて Claude に伝わります。

## 確認済みのこと

- 2 つのインストール方法を、このリポジトリを使って別の Claude Code 設定で実行しました(2.1.358)。マーケットプレイスの追加、インストール、インストールされたコピーからの MCP サーバーの起動、56 個のツールの一覧、空のホームフォルダーを対象にしたインストールスクリプトの実行を確認しました。
- ツールはオフラインテストで確認しています。作者はリポジトリをプロジェクトとして開き、Live 12.4.6 と 12.4.7 で使っています。
- `AV Render` と `AV Send` の最近の変更は、まだ Live で確認していません。
- プラグインとしてインストールした実際のセッションでまだ確認していないこと: setup スキル、確認用 hook の確認ダイアログ、エージェント。一覧は `docs/design/plugin.md` の 11 節にあります。

## 開発

リポジトリのルートで実行します。

```
claude plugin validate .
(cd mcp_server && uv run pytest)
uv run --python 3.11 python -m unittest discover -s remote_script/tests -v
```

`claude plugin validate` に `--strict` は付けないでください。ルートの `CLAUDE.md` に関する警告で失敗します。

`docs/` にある設計文書、セットアップガイド、API の記録は韓国語です。

## サポート

このプラグインが役に立ったら、[Buy Me a Coffee](https://www.buymeacoffee.com/ssojux2) で開発を支援できます。QR コードを読み取るか、リンクを開いてください。

![Buy Me a Coffee の QR コード](assets/donate-qr.png)

## ライセンス

MIT ライセンスです。全文は `LICENSE` にあります。

## 未定のこと

- アイコンはありません。
- 公開のプラグインディレクトリには登録していません。公開しているのはこのリポジトリだけです。
