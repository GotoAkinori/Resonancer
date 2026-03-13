import psycopg2
import uuid
from contextlib import contextmanager
from typing import List, Dict, Any, Optional
from psycopg2.extras import DictCursor, register_uuid

from backend.app.config import settings

# --- Psycopg2 Global Configuration ---
# Pythonのuuid.UUIDオブジェクトをPostgreSQLのUUID型として正しく扱えるようにアダプタを登録します。
# これにより、クエリパラメータでUUIDオブジェクトを直接使用できます。
register_uuid()


# SQLAlchemy形式のURLをpsycopg2が解釈できるDSN（Data Source Name）に変換
# "postgresql+psycopg2://" スキームを "postgresql://" に変更します。
DSN = settings.DATABASE_URL.replace("postgresql+psycopg2://", "postgresql://")

@contextmanager
def get_db_connection():
    """
    データベース接続をコンテキストマネージャとして提供します。
    `with`ブロックを抜ける際に自動的に接続をクローズします。
    """
    conn = None
    try:
        conn = psycopg2.connect(DSN)
        yield conn
    finally:
        if conn:
            conn.close()

def create_conversation(title: str) -> uuid.UUID:
    """
    新しい会話を作成し、その `conversation_id` (UUID) を返します。

    Args:
        title: 会話のタイトル。

    Returns:
        新しく作成された会話のUUID。
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO conversations (title) VALUES (%s) RETURNING conversation_id",
                (title,)
            )
            # register_uuid()により、fetchone()は既にuuid.UUIDオブジェクトを返す
            conversation_id = cur.fetchone()[0]
            conn.commit()
            return conversation_id

def create_message(conversation_id: uuid.UUID, role: str, content: str):
    """
    指定された会話に新しいメッセージを保存します。

    Args:
        conversation_id: メッセージが属する会話のUUID。
        role: メッセージの送信者 ('user' または 'assistant')。
        content: メッセージの本文。
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s)",
                (conversation_id, role, content)
            )
            conn.commit()

def get_conversation_history(conversation_id: uuid.UUID) -> List[Dict[str, Any]]:
    """
    指定された会話の全メッセージ履歴を作成日時の昇順で取得します。

    Args:
        conversation_id: 履歴を取得する会話のUUID。

    Returns:
        メッセージのリスト。各メッセージは辞書形式です。
    """
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute(
                """
                SELECT role, content, created_at
                FROM messages
                WHERE conversation_id = %s
                ORDER BY created_at ASC
                """,
                (conversation_id,)
            )
            history = [dict(row) for row in cur.fetchall()]
            return history

def get_conversation(conversation_id: uuid.UUID) -> Optional[Dict[str, Any]]:
    """
    指定されたUUIDに一致する会話情報を取得します。

    Args:
        conversation_id: 取得する会話のUUID。

    Returns:
        会話情報の辞書。見つからない場合はNone。
    """
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute(
                "SELECT * FROM conversations WHERE conversation_id = %s",
                (conversation_id,)
            )
            conversation = cur.fetchone()
            return dict(conversation) if conversation else None
