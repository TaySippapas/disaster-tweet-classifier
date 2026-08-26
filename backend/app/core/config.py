from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    hf_token: str = ""
    base_model: str = "unsloth/Llama-3.2-1B-Instruct"
    lora_adapter_dir: str = "../models/llama-1b-disaster-lora"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]


settings = Settings()
