from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, model_validator
from typing import Literal, Optional
from pathlib import Path

# このファイル(config.py)の親の親のディレクトリ(backend/)にある`.env`ファイルを指すようにパスを構築
# これにより、どのディレクトリから実行されても.envファイルを正しく読み込める
env_path = Path(__file__).resolve().parent.parent / '.env'

class Settings(BaseSettings):
    """
    アプリケーションの設定を管理します。
    .envファイル、環境変数から値を読み込みます。
    """
    # .envファイルを読み込む設定
    model_config = SettingsConfigDict(env_file=env_path, env_file_encoding='utf-8', extra='ignore')

    # 使用するAIプロバイダー
    AI_PROVIDER: Literal['gemini', 'openai'] = Field(..., description="The AI provider to use ('gemini' or 'openai')")

    # LLM連携設定
    GOOGLE_API_KEY: Optional[str] = Field(default=None, description="Google Gemini API Key")
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API Key")

    # LLMバイパスモード
    BYPASS_LLM: bool = Field(default=False, description="LLM API呼び出しをバイパスして固定応答を返すか")

    # --- Database Settings ---
    DB_HOST: str = Field(default="localhost", description="Database host")
    DB_PORT: int = Field(default=5432, description="Database port")
    DB_USER: str = Field(default="app_user", description="Database user")
    DB_PASSWORD: str = Field(default="app_pass", description="Database password")
    DB_NAME: str = Field(default="resonancer_db", description="Database name")

    @property
    def DATABASE_URL(self) -> str:
        """
        SQLAlchemyなどのためのデータベース接続文字列を生成します。
        - ドライバ: psycopg2
        """
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @model_validator(mode='after')
    def check_api_keys(self) -> 'Settings':
        if self.AI_PROVIDER == 'gemini' and not self.GOOGLE_API_KEY:
            raise ValueError('AI_PROVIDER "gemini" を指定した場合、GOOGLE_API_KEYは必須です。')
        if self.AI_PROVIDER == 'openai' and not self.OPENAI_API_KEY:
            raise ValueError('AI_PROVIDER "openai" を指定した場合、OPENAI_API_KEYは必須です。')
        return self

# 設定オブジェクトのインスタンスを作成
# このモジュールがインポートされた時点で、設定が読み込まれ、検証されます。
settings = Settings()