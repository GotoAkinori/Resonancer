import pytest
import uuid
import time
from backend.app.db import crud

@pytest.fixture(autouse=True)
def override_db_host(monkeypatch):
    """
    テスト実行時のみ、DBホスト名を'localhost'に動的に書き換えるためのフィクスチャ。
    
    - `autouse=True` により、このファイル内の全テストで自動的に有効化される。
    - `monkeypatch`を使い、テスト実行中だけ `crud.DSN` の値を変更する。
    - これにより、ホストマシンからDockerコンテナ内のDBに接続できるようになる。
    """
    new_dsn = crud.DSN.replace("@db:", "@localhost:")
    monkeypatch.setattr(crud, 'DSN', new_dsn)


@pytest.fixture(scope="function")
def test_conversation():
    """
    Pytestフィクスチャ: テスト用の会話をセットアップし、テスト後にクリーンアップします。

    このフィクスチャは、このファイル内の各テスト関数の実行前に呼び出されます。

    セットアップ:
    - "test_crud" というタイトルの新しい会話を作成します。

    Yields:
    - 作成された会話の `conversation_id` (UUID)。

    ティアダウン:
    - テスト終了後、作成した会話をデータベースから削除します。
      (`messages`テーブルの関連レコードは `ON DELETE CASCADE` により自動的に削除されます)
    """
    # --- セットアップ ---
    test_title = "test_crud"
    conversation_id = crud.create_conversation(title=test_title)
    
    # --- テスト関数へconversation_idを渡す ---
    yield conversation_id
    
    # --- ティアダウン ---
    # get_db_connectionを直接使って、テスト対象の関数とは独立してクリーンアップ
    with crud.get_db_connection() as conn:
        with conn.cursor() as cur:
            # テストで作成した会話レコードを削除
            cur.execute("DELETE FROM conversations WHERE conversation_id = %s", (conversation_id,))
            conn.commit()


def test_create_and_get_conversation(test_conversation):
    """
    テストケース: 会話の作成と取得
    - フィクスチャによって会話が作成されることを前提とする。
    - 作成された会話を `get_conversation` で正しく取得できるかテストする。
    """
    conversation_id = test_conversation
    
    # conversation_idがUUIDであることを確認
    assert isinstance(conversation_id, uuid.UUID)
    
    # get_conversation関数で会話を取得
    conversation = crud.get_conversation(conversation_id)
    
    # 取得した会話データが正しいか検証
    assert conversation is not None
    assert conversation["conversation_id"] == conversation_id
    assert conversation["title"] == "test_crud"


def test_create_and_get_message(test_conversation):
    """
    テストケース: メッセージの作成と取得
    - `create_message` でメッセージを保存できるかテストする。
    - `get_conversation_history` で保存したメッセージを取得できるかテストする。
    """
    conversation_id = test_conversation
    
    # 1. メッセージを作成
    role = "user"
    content = "こんにちは、これはテストメッセージです。"
    crud.create_message(conversation_id, role, content)
    
    # 2. 会話履歴を取得
    history = crud.get_conversation_history(conversation_id)
    
    # 3. 結果を検証
    assert len(history) == 1
    message = history[0]
    assert message["role"] == role
    assert message["content"] == content


def test_get_conversation_history_order(test_conversation):
    """
    テストケース: 会話履歴の順序
    - 複数のメッセージが、作成された順序（昇順）で正しく取得できるかテストする。
    """
    conversation_id = test_conversation
    
    # タイムスタンプが明確に異なるように、間にわずかな遅延を入れる
    crud.create_message(conversation_id, "user", "最初のメッセージ")
    time.sleep(0.01)
    crud.create_message(conversation_id, "assistant", "2番目のメッセージ")
    time.sleep(0.01)
    crud.create_message(conversation_id, "user", "3番目のメッセージ")
    
    # 履歴を取得
    history = crud.get_conversation_history(conversation_id)
    
    # 結果を検証
    assert len(history) == 3
    assert history[0]["content"] == "最初のメッセージ"
    assert history[1]["content"] == "2番目のメッセージ"
    assert history[2]["content"] == "3番目のメッセージ"

def test_get_nonexistent_conversation():
    """
    テストケース: 存在しない会話の取得
    - 存在しないUUIDで会話を取得しようとした場合、Noneが返されることをテストする。
    """
    non_existent_uuid = uuid.uuid4()
    conversation = crud.get_conversation(non_existent_uuid)
    assert conversation is None
