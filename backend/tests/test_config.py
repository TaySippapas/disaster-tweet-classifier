from app.core.config import Settings, settings


def test_default_settings_point_at_the_finetuned_llama():
    assert settings.base_model == "unsloth/Llama-3.2-1B-Instruct"
    assert "llama-1b-disaster-lora" in settings.lora_adapter_dir


def test_cors_allows_both_docker_and_vite_dev_origins():
    assert "http://localhost:3000" in settings.cors_origins
    assert "http://localhost:5173" in settings.cors_origins


def test_settings_read_overrides_from_the_environment(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "test-token")
    monkeypatch.setenv("LORA_ADAPTER_DIR", "/app/models/somewhere-else")

    overridden = Settings()

    assert overridden.hf_token == "test-token"
    assert overridden.lora_adapter_dir == "/app/models/somewhere-else"


def test_settings_ignore_unrelated_environment_variables(monkeypatch):
    monkeypatch.setenv("SOME_UNRELATED_VAR", "whatever")

    Settings()  # extra="ignore" — must not raise
