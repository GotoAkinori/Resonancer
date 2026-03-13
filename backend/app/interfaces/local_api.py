from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .base import ChatInterface

class ChatRequest(BaseModel):
    user_id: str
    message: str

class LocalApiInterface(ChatInterface):
    """
    開発・検証用の簡易インターフェース。
    Slack等の代わりに、REST API経由でメッセージを送受信する。
    """
    
    def __init__(self, app_router: APIRouter):
        super().__init__()
        self.router = app_router
        # ルート定義
        self.router.add_api_route("/chat/message", self.receive_message_via_api, methods=["POST"])

    async def start(self):
        # FastAPIの一部として動くため、特別な起動処理は不要
        print("Local API Interface ready.")

    async def send_message(self, user_id: str, message: str):
        # APIレスポンスとして返す設計にするため、ここではログ出力のみにとどめる
        # 実際の非同期通知が必要な場合はここでWebSocket等を使う
        print(f"[Output to {user_id}]: {message}")
        return message

    async def receive_message_via_api(self, req: ChatRequest):
        """
        Web/Swagger UIからの入力を受け取るエンドポイント
        """
        if not self.message_handler:
            raise HTTPException(status_code=500, detail="Handler not configured")
        
        # AIオーケストレーター等のロジックを呼び出し
        response = await self.message_handler(req.user_id, req.message)
        
        return {"response": response}