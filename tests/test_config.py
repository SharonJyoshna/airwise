from app.config import Config


def test_defaults_include_model_chain(monkeypatch):
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    assert len(Config().gemini_models) == 3


def test_models_parsed_from_env(monkeypatch):
    monkeypatch.setenv("GEMINI_MODELS", " a , b ,,c ")
    assert Config().gemini_models == ("a", "b", "c")


def test_key_and_port_from_env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret")
    monkeypatch.setenv("PORT", "9000")
    config = Config()
    assert config.gemini_api_key == "secret" and config.port == 9000
