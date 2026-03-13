# Resonancer アーキテクチャ案

`note.md`で定義された「思考が同期された状態を作るプロセス」を実現するためのシステムアーキテクチャ案。
チャットツールとの連携による入力ハードルの低減と、AIによる分析・介入を中核に据える。

## 構成図

```mermaid
graph TD
    subgraph "ユーザー (User)"
        U1[テーマオーナー]
        U2[現場メンバー]
    end

    subgraph "インターフェース層 (Interface Layer)"
        IF_Chat[Slack / Teams ボット]
        IF_Web[Webアプリケーション<br>ダッシュボード/管理画面]
    end

    subgraph "アプリケーション層 (Application Layer)"
        API[APIサーバ<br>Orchestrator]
    end

    subgraph "AIオーケストレーション層 (AI Orchestration Layer)"
        AIO[AIオーケストレーター]
    end

    subgraph "データ層 (Data Layer)"
        DB_Rel[リレーショナルDB<br>PostgreSQL, etc.]
        DB_Vec[ベクトルDB<br>Chroma, Pinecone, etc.]
    end

    subgraph "外部サービス (External Services)"
        LLM[大規模言語モデル<br>GPT, Gemini, etc.]
        EXT[外部データソース<br>Jira, GitHub, etc.]
    end

    U1 --> IF_Web
    U1 --> IF_Chat
    U2 --> IF_Chat

    IF_Chat --> API
    IF_Web --> API

    API --> AIO
    API --> DB_Rel
    API --> DB_Vec

    AIO --> LLM
    AIO --> DB_Vec
    AIO --> EXT

    style U1 fill:#cde4ff
    style U2 fill:#cde4ff
    style IF_Chat fill:#d5e8d4
    style IF_Web fill:#d5e8d4
    style API fill:#ffe6cc
    style AIO fill:#f8cecc
    style DB_Rel fill:#dae8fc
    style DB_Vec fill:#dae8fc
    style LLM fill:#e1d5e7
    style EXT fill:#e1d5e7
```

## 主要コンポーネント

- **インターフェース層 (Interface Layer)**
  - **Slack/Teams ボット**: 現場メンバーが日常的に使うツールから、気軽に意見や疑問を投稿するための主要な入力チャネル。
  - **Webアプリケーション**: テーマオーナーが戦略を提示したり、AIによって整理・可視化された意見の全体像や同期状況を確認したりするためのダッシュボード。
- **アプリケーション層 (Application Layer)**
  - **APIサーバ**: 全体の司令塔。インターフェースからのリクエストを受け取り、AIオーケストレーターへの指示やデータベースへの記録を行う。
- **AIオーケストレーション層 (AI Orchestration Layer)**
  - **AIオーケストレーター**: Resonancerの核となる部分。`note.md`の各プロセス（事前検証、スクリーニング、深掘り、形骸化監視）を実行するためのロジックとプロンプトを管理し、LLM APIを呼び出す。
- **データ層 (Data Layer)**
  - **リレーショナルDB**: ユーザー情報、テーマ、投稿された生の意見、同期済みのステートメントなど、構造化されたデータを永続化する。
  - **ベクトルDB**: 全てのテキストデータ（戦略、意見、回答など）をベクトル化して保存する。意味的な類似度検索、矛盾の検出、クラスタリング、形骸化の監視に利用する。
- **外部サービス (External Services)**
  - **大規模言語モデル (LLM)**: 文章の要約、矛盾チェック、質問生成、分類など、AI機能の基盤となる。
  - **外部データソース**: （将来的拡張）「同期の形骸化」を検知するために、プロジェクト管理ツールやドキュメントツールから最新の活動状況を取り込む。

## データフローの例（1サイクル）

1.  **テーマ提示**: オーナーがWebアプリから戦略を投稿 → APIが受け取り、AIオーケストレーターがLLMで「事前検証」 → 確定後、DBに保存し、ベクトル化してベクトルDBへ。
2.  **意見収集**: メンバーがSlackで疑問を投稿 → APIが受け取りDBへ保存 → AIオーケストレーターがLLMとベクトルDBで「スクリーニングと矛盾抽出」を実施。
3.  **応答と深掘り**: オーナーが抽出された疑問に回答 → AIオーケストレーターがベクトルDBで過去の発言と照合し、LLMで「深掘り質問」を生成。対話を通じて回答を練り上げる。
4.  **同期と監視**: 合意内容を「同期済み」として記録 → AIオーケストレーターの監視モジュールが、外部データソース等との乖離をベクトルDBで定期的にチェックし、必要に応じて新たなサイクルを促す。

## フォルダ構成

```
c:\work\tech\Resonancer\
│
├── docker-compose.yml
├── install.bat
├── run.bat
│
└── backend\
    │
    ├── requirements.txt
    │
    └── app\
        ├── __init__.py
        ├── main.py
        │
        ├── core\
        │   ├── __init__.
        │   └── orchestrator.py
        │
        └── interfaces\
            ├── __init__.py
            ├── base.py
            └── local_api.py
```


