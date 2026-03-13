import pytest
from unittest.mock import patch, AsyncMock
import os
import importlib

# トップレベルでのインポートは、テスト収集時に環境変数がないと失敗するため避ける
# from .orchestrator import AIOrchestrator

@pytest.mark.asyncio
async def test_process_message_no_bypass():
    """LLMバイパスモードが無効の場合、LLMクライアントが呼び出されることをテストする"""
    # --- Setup ---
    mock_env = {
        "AI_PROVIDER": "gemini",
        "GOOGLE_API_KEY": "AIza-test-key",
        "BYPASS_LLM": "False"
    }
    with patch.dict(os.environ, mock_env, clear=True):
        # 環境変数を設定した後にモジュールをインポート/リロードする
        from app.core import orchestrator
        from app import config
        importlib.reload(config)
        importlib.reload(orchestrator)

        # LLMクライアントのモックを作成
        mock_llm = AsyncMock()
        mock_llm.ainvoke.return_value.content = "Mocked LLM response"

        # orchestrator内のget_llm_clientをパッチする
        with patch('app.core.orchestrator.get_llm_client', return_value=mock_llm) as mock_get_llm_client:
            # --- Act ---
            orchestrator_instance = orchestrator.AIOrchestrator()
            message = "サンプルメッセージ"
            result = await orchestrator_instance.process_message("test_user", message)

            # --- Assert ---
            # LLMクライアントが初期化時に呼び出されたことを確認
            mock_get_llm_client.assert_called_once()
            # LLMクライアントのainvokeメソッドが呼び出されたことを確認
            orchestrator_instance.llm_client.ainvoke.assert_called_once()
            # 結果がモックの応答と一致することを確認
            assert result == "Mocked LLM response"

@pytest.mark.asyncio
async def test_process_message_with_bypass():
    """LLMバイパスモードが有効の場合、固定応答が返されることをテストする"""
    # --- Setup ---
    mock_env = {
        # AI_PROVIDERは必須フィールドなので、テストに関係なくてもダミー値を入れる
        "AI_PROVIDER": "gemini",
        "GOOGLE_API_KEY": "dummy-key",
        "BYPASS_LLM": "True"
    }
    with patch.dict(os.environ, mock_env, clear=True):
        # 環境変数を設定した後にモジュールをインポート/リロードする
        from app.core import orchestrator
        from app import config
        importlib.reload(config)
        importlib.reload(orchestrator)

        # --- Act ---
        orchestrator_instance = orchestrator.AIOrchestrator()
        message = "サンプルメッセージ"
        result = await orchestrator_instance.process_message("test_user", message)

        # --- Assert ---
        assert result == "[LLM Bypass] 固定応答: ご意見ありがとうございます。"