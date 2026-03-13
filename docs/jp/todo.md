# Resonancer 実装計画

## 0. 現状 (Current Status)
- [x] FastAPIサーバー構築 (Skeleton)
- [x] 開発用APIインターフェース実装 (`/chat/message`)
- [x] AIオーケストレーター（Mock）実装
- [x] テスト環境（unittest）整備
- [x] LLMバイパスモードの実装とテスト

---

## 1. LLM連携の実装 (AI Integration)
**目標**: AIオーケストレーターが設定に応じてGeminiまたはOpenAI APIを使用して応答を生成できるようにする。

### 1-1. 環境設定とクライアント初期化
- [x] `python-dotenv` 等を使った環境変数管理の実装
    - [x] `.env` ファイル読み込み処理
    - [x] `AI_PROVIDER` に応じたAPIキーの取得確認
- [x] **[Test]** 環境変数がロードできない場合のエラーハンドリングテスト

### 1-2. LangChain 基本実装
- [x] `AI_PROVIDER` の設定に応じて `ChatGoogleGenerativeAI` または `ChatOpenAI` を初期化する処理の実装
- [ ] シンプルなプロンプトテンプレートの定義（システムプロンプト設定）
- [x] `Orchestrator` 内で選択されたLangChainクライアントを呼び出すロジックの実装（Mock解除）
- [x] **[Test]** LangChainの呼び出しをMock化した単体テスト（APIを消費せずにロジック確認）

---

## 2. データベース接続とデータモデル (Database Foundation)
**目標**: 会話ログをPostgreSQLに保存するための基盤を作る。
**Note**: ORM/マイグレーションツール(SQLAlchemy/Alembic)は使用せず、手動のSQLで管理する方針。

### 2-1. DB接続設定
- [x] DB接続情報を環境変数から読み込む設定 (`config.py`, `.env`)
- [x] Dockerコンテナ(`db`)との疎通確認 (SQL実行成功)

### 2-2. データモデル定義
- [x] テーブル作成スクリプト (`backend/db/init.sql`) の作成
- [x] `Conversation` (スレッド) テーブルの定義
- [x] `Message` テーブルの定義
- [ ] `User` モデルの定義 (id, name, created_at)
- [x] **[Test]** DBコンテナを用いたテーブル作成の結合テスト (SQL実行成功)

### 2-3. リポジトリ層の実装 (CRUD)
- [ ] ユーザー登録・取得関数 (`create_user`, `get_user`)
- [x] 会話作成・取得関数 (`create_conversation`, `get_conversation`)
- [x] メッセージ保存関数 (`create_message`)
- [x] 会話履歴取得関数 (`get_conversation_history`)
- [x] **[Test]** 各CRUD操作の単体テスト（インメモリDBまたはテスト用DB使用）

---

## 3. 会話ログの永続化と文脈維持 (Persistence & Context)
**目標**: ユーザーの過去の発言を踏まえてAIが返答できるようにする。

### 3-1. オーケストレーターとDBの統合
- [ ] メッセージ受信時に `Message` テーブルへユーザー入力を保存する処理
- [ ] AI応答生成後に `Message` テーブルへAI応答を保存する処理
- [ ] **[Test]** オーケストレーター経由でデータが保存されるか確認する統合テスト

### 3-2. 文脈（History）の注入
- [ ] 過去の会話履歴（直近N件）をDBから取得するロジック
- [ ] LangChainの `MessagesPlaceholder` 等を使って履歴をプロンプトに含める
- [ ] **[Test]** 履歴データがある状態で、AIへの入力プロンプトが正しく構成されるかのテスト

---

## 4. ベクトル検索とRAG (Vector Search & RAG)
**目標**: 過去の膨大なログやドキュメントから関連情報を検索して回答に活かす。

### 4-1. pgvector の準備
- [x] `Message` テーブル等に `vector` カラムを追加
- [x] `pgvector` 拡張の有効化確認

### 4-2. 埋め込み (Embedding) 実装
- [ ] `OpenAIEmbeddings` を使ったテキストベクトル化処理の実装
- [ ] メッセージ保存時にベクトル値も同時に保存するように修正
- [ ] **[Test]** テキストを入力してベクトル値が返ってくるかの単体テスト

### 4-3. 類似検索の実装
- [ ] コサイン類似度を用いた検索クエリの実装
- [ ] オーケストレーター内で「関連する過去の意見」を検索する処理
- [ ] 検索結果をプロンプト（コンテキスト）に追加する処理
- [ ] **[Test]** 特定のキーワードで検索し、意図した過去ログがヒットするかのテスト