from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Travel Planning AI"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173"
    llm_provider: str = "groq"
    llm_model: str = "llama-3.3-70b-versatile"
    llm_fallback_model: str = ""
    groq_api_key: str = ""
    openai_api_key: str = ""
    openai_base_url: str = ""
    llm_timeout_seconds: int = 45
    llm_max_retries: int = 2
    tavily_api_key: str = ""
    aviation_stack_api_key: str = ""
    openweather_api_key: str = ""
    database_url: str = ""
    mcp_aviation_command: str = ""
    mcp_weather_command: str = ""
    mcp_weather_args: str = "-m,app.mcp.weather_server"
    mcp_aviation_args: str = "-m,aviationstack_mcp,mcp,run"
    enable_external_mcp: bool = False
    logfire_enabled: bool = False
    logfire_token: str = ""
    logfire_service_name: str = "waypoint-travel-api"
    logfire_environment: str = "development"
    langfuse_enabled: bool = False
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"
    observability_capture_inputs: bool = False
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()
