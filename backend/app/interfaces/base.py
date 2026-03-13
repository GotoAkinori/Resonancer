from abc import ABC, abstractmethod
from typing import Any, Callable, Awaitable

class ChatInterface(ABC):
    """
    外部チャットツール（Slack, Teams, Webなど）との連携用基底クラス。
    新しいツールに対応する場合は、このクラスを継承して実装する。
    """

    def __init__(self):
        self.message_handler: Callable[[str, str], Awaitable[str]] = None

    def set_on_message_received(self, handler: Callable[[str, str], Awaitable[str]]):
        """
        メッセージ受信時に呼び出すビジネスロジック（AIオーケストレーター）を登録する。
        handler(user_id, message_text) -> response_text
        """
        self.message_handler = handler

    @abstractmethod
    async def start(self):
        """インターフェースの起動処理（Webhookの待機やポーリング開始など）"""
        pass

    @abstractmethod
    async def send_message(self, user_id: str, message: str):
        """ユーザーへのメッセージ送信処理"""
        pass