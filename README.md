# AGENT ARCADE — 骨格リポジトリ

Next Tokyo '26 ブースデモ③用。Antigravity 2.0 のサブエージェントに縁日アーケードを
建設させるための「土台」。ロビーと進捗表示の仕組みは人間側で保証済みなので、
エージェントには **ゲーム実装だけ**を任せる（指示は [SPEC.md](SPEC.md)）。

検証手順の全体像は `next-tokyo-booth/docs/agy2-demo-verification-guide.md` を参照。

## 使い方

1. このディレクトリを Mac 側の新規リポジトリ `agent-arcade` としてコピーする
2. ローカルサーバーで起動する（`file://` 直開きだと fetch が失敗するので必ずサーバー経由で）:

   ```bash
   python3 -m http.server 8000
   # → http://localhost:8000/
   ```

3. Antigravity にはリポジトリルートを開かせ、ミッションプロンプト（検証ガイド Phase 4 参照）を投入する

## 仕組み

- `games.json` — ラインナップ定義。**人間だけが編集**する（Phase 3 の結果で採用ゲームを絞る）
- `games/<id>/status.json` — 各サブエージェントが書く進捗ファイル。ロビーが 2 秒ごとにポーリングし、
  筐体表示を自動で切り替える:

  | status.json | 筐体の表示 |
  |-------------|-----------|
  | ファイルなし | 🔒 COMING SOON（QUEUED） |
  | `{"status":"running","progress":64,...}` | BUILDING… 64%（進捗バー） |
  | `{"status":"done",...}` | 実ゲームのライブプレビュー + PRESS START（クリックでプレイ） |

- 共有ファイルへの書き込みが無いので、何体並列で走ってもコンフリクトしない

## 動作テスト（エージェントなしで点灯確認）

```bash
mkdir -p games/pong
echo '{"status":"running","progress":30,"agent":"agent-02","message":"パドル操作を実装中…"}' > games/pong/status.json
# → 数秒以内に PONG の筐体が BUILDING… 30% に変わる

echo '{"status":"done","progress":100,"agent":"agent-02","message":"完成"}' > games/pong/status.json
# → games/pong/index.html があればライブプレビューが点灯する
```

## リセット（テイク撮り直し）

```bash
rm -rf games/* && git checkout games 2>/dev/null; true
```

`games/` を空にすれば全筐体が QUEUED に戻る。ロビーの TIME はページリロードで 00:00:00 に戻る。

## 撮影メモ

- 完成筐体には実ゲームが縮小 iframe でライブ表示される。「カビネットに次々ゲームが灯る」
  タイムラプスはこのロビー画面を長回しで録る
- HUD の COST は `games.json` の `cost` に文字列を入れると表示される（実測値を後から入れる運用）
