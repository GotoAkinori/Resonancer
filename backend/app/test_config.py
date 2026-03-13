import pytest
from unittest.mock import patch
import os
from pydantic import ValidationError

def test_load_gemini_success():
    """AI_PROVIDER='gemini'で正常にロードされるか"""
    mock_env = {
        "AI_PROVIDER": "gemini",
        "GOOGLE_API_KEY": "AIza-test-key",
    }
    with patch.dict(os.environ, mock_env, clear=True):
        import importlib
        from . import config
        importlib.reload(config)
        assert config.settings.AI_PROVIDER == "gemini"
        assert config.settings.GOOGLE_API_KEY == "AIza-test-key"

def test_load_openai_success():
    """AI_PROVIDER='openai'で正常にロードされるか"""
    mock_env = {
        "AI_PROVIDER": "openai",
        "OPENAI_API_KEY": "sk-test-key",
    }
    with patch.dict(os.environ, mock_env, clear=True):
        import importlib
        from . import config
        importlib.reload(config)
        assert config.settings.AI_PROVIDER == "openai"
        assert config.settings.OPENAI_API_KEY == "sk-test-key"

def test_load_gemini_missing_key_fails():
    """AI_PROVIDER='gemini'でAPIキーがない場合にエラーになるか"""
    mock_env = {"AI_PROVIDER": "gemini"}
    with patch.dict(os.environ, mock_env, clear=True):
        with pytest.raises(ValidationError):
            import importlib
            from . import config
            importlib.reload(config)

def test_load_openai_missing_key_fails():
    """AI_PROVIDER='openai'でAPIキーがない場合にエラーになるか"""
    mock_env = {"AI_PROVIDER": "openai"}
    with patch.dict(os.environ, mock_env, clear=True):
        with pytest.raises(ValidationError):
            import importlib
            from . import config
            importlib.reload(config)

def test_load_invalid_provider_fails():
    """不正なAI_PROVIDERでエラーになるか"""
    mock_env = {"AI_PROVIDER": "invalid_provider", "GOOGLE_API_KEY": "dummy"}
    with patch.dict(os.environ, mock_env, clear=True):
        with pytest.raises(ValidationError):
            import importlib
            from . import config
            importlib.reload(config)