from fastapi import FastAPI

# アプリケーション起動時に設定を読み込み、不足していればエラーで即時終了させる
from app.config import settings

from app.core.orchestrator import AIOrchestrator
from app.interfaces.local_api import LocalApiInterface

app = FastAPI(title="Resonancer API")

# 1. コンポーネントの初期化
orchestrator = AIOrchestrator()

# 2. インターフェースの選択
# 将来的には設定ファイル等で SlackInterface などと切り替え可能にする
chat_interface = LocalApiInterface(app.router)

# 3. 依存関係の注入 (Wiring)
# インターフェースからの入力をオーケストレーターに渡す設定
chat_interface.set_on_message_received(orchestrator.process_message)

@app.on_event("startup")
async def startup_event():
    """アプリケーション起動時の処理"""
    await chat_interface.start()

@app.get("/")
async def root():
    return {"message": "Resonancer Core is running"}

# 実行コマンド例:
# uvicorn app.main:app --reload --host 0.0.0.0 --port 8000