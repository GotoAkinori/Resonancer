# Resonancer データモデル設計

## 1. 概要
Resonancerのデータ永続化層の設計。
PostgreSQLをリレーショナルデータベースとして使用し、`pgvector`拡張を用いてベクトル検索機能を統合する。
会話ログそのものではなく、AIによって要約・抽出された「インサイト」をベクトル化して検索対象とする。

## 2. ER図 (Entity Relationship Diagram)

```mermaid
erDiagram
    users ||--o{ conversations : "has many"
    conversations ||--o{ messages : "contains"
    conversations ||--o{ conversation_summaries : "has"

    users {
        int id PK
        string name
        datetime created_at
    }

    conversations {
        int id PK
        int user_id FK
        string title
        datetime created_at
    }

    messages {
        int id PK
        int conversation_id FK
        string role "user/assistant/system"
        text content
        datetime created_at
    }

    conversation_summaries {
        int id PK
        int conversation_id FK
        text content "Summary / Insight"
        vector embedding "For Vector Search"
        datetime created_at
    }
```

## 3. テーブル定義

### 3.1. users (ユーザー)
アプリケーションの利用者（テーマオーナー、メンバー）を管理するテーブル。

| カラム名 | データ型 | 制約 | 説明 |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | PK, Auto Increment | ユーザーID |
| `name` | `String` | Not Null | 表示名 / ユーザー名 |
| `created_at` | `DateTime` | Default: Now | 作成日時 |

### 3.2. conversations (会話スレッド)
一連の対話セッションを管理するテーブル。

| カラム名 | データ型 | 制約 | 説明 |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | PK, Auto Increment | 会話ID |
| `user_id` | `Integer` | FK (`users.id`) | 会話所有者 |
| `title` | `String` | Nullable | 会話のタイトル（自動生成または手動） |
| `created_at` | `DateTime` | Default: Now | 作成日時 |

### 3.3. messages (メッセージ)
会話内の個々の発言を管理するテーブル。ベクトル検索の対象となる。

| カラム名 | データ型 | 制約 | 説明 |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | PK, Auto Increment | メッセージID |
| `conversation_id` | `Integer` | FK (`conversations.id`) | 紐づく会話ID |
| `role` | `String` | Not Null | 発言者の役割 (`user`, `assistant`, `system`) |
| `content` | `Text` | Not Null | メッセージ本文 |
| `embedding` | `Vector` | Nullable | ベクトル埋め込み表現 (pgvector使用)<br>※次元数はモデル依存 (例: OpenAI=1536, Gemini=768) |
| `created_at` | `DateTime` | Default: Now | 作成日時 |

## 4. 技術選定

*   **ORM**: SQLAlchemy
*   **Vector Extension**: `pgvector`
    *   Dockerイメージ: `pgvector/pgvector:pg16`
    *   SQLAlchemyでの利用: `mapped_column(Vector(dim))` のように定義