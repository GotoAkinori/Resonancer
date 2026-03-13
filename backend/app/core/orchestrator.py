import asyncio
from app.config import settings
from langchain_core.language_models.chat_models import BaseChatModel

def get_llm_client() -> BaseChatModel:
    """設定に応じて適切なLLMクライアントを初期化して返すファクトリ関数"""
    if settings.AI_PROVIDER == 'gemini':
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=settings.GOOGLE_API_KEY, convert_system_message_to_human=True)
    elif settings.AI_PROVIDER == 'openai':
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4-turbo-preview", openai_api_key=settings.OPENAI_API_KEY)
    else:
        # Pydanticのバリデーションにより、通常ここには到達しない
        raise ValueError(f"サポートされていないAIプロバイダーです: {settings.AI_PROVIDER}")

class AIOrchestrator:
    """
    AIロジックの中核。
    入力を受け取り、検証・深掘り・回答生成を行う。
    """
    def __init__(self):
        self.llm_client: Optional[BaseChatModel] = None
        if settings.BYPASS_LLM:
            print("LLM Bypass Mode: Enabled")
        else:
            # 設定に基づいてLLMクライアントを初期化
            self.llm_client = get_llm_client()
            print(f"AI Provider: {settings.AI_PROVIDER}")

    async def process_message(self, user_id: str, message: str) -> str:
        """
        ユーザーからのメッセージを処理するメインフロー
        """
        if settings.BYPASS_LLM:
            analysis = "[LLM Bypass] 固定応答: ご意見ありがとうございます。"
        else:
            if not self.llm_client:
                return "エラー: LLMクライアントが初期化されていません。"
            
            from langchain_core.messages import HumanMessage
            # TODO: より高度なプロンプトテンプレートを使用する
            response = await self.llm_client.ainvoke([HumanMessage(content=message)])
            analysis = response.content

        return analysis