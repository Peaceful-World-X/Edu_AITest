"""Application settings loaded from environment variables / .env.

Usage:

    from config import settings

    llm = LLM(model=settings.LLM_MODEL, backend=settings.LLM_BACKEND)

Values come from process environment variables and `.env` files discovered
between the working directory and its Git repository root. The repository
root file has priority, so one shared configuration can serve every example.
"""

import os
from enum import StrEnum
from pathlib import Path
from typing import Optional

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Backend(StrEnum):
    OPENAI = "openai"
    OPENROUTER = "openrouter"
    ANTHROPIC = "anthropic"
    LOCALHOST = "localhost"


_BACKEND_FALLBACK_KEYS: dict[Backend, str] = {
    Backend.OPENAI: "OPENAI_API_KEY",
    Backend.OPENROUTER: "OPENROUTER_API_KEY",
    Backend.ANTHROPIC: "ANTHROPIC_API_KEY",
    Backend.LOCALHOST: "OPENAI_API_KEY",
}


def _discover_env_files() -> tuple[Path, ...]:
    """Find dotenv files without tying the package to one repository layout."""
    explicit = os.environ.get("MINIMAL_AGENT_ENV_FILE")
    if explicit:
        return (Path(explicit).expanduser().resolve(),)

    current = Path.cwd().resolve()
    directories: list[Path] = []
    found_git_root = False

    for directory in (current, *current.parents):
        directories.append(directory)
        if (directory / ".git").exists():
            found_git_root = True
            break

    if not found_git_root:
        directories = [current]

    env_files = tuple(
        directory / ".env"
        for directory in directories
        if (directory / ".env").is_file()
    )
    return env_files or (current / ".env",)


_ENV_FILES = _discover_env_files()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # pydantic-settings lets later files override earlier ones. Discovery
        # returns paths from the working directory out to the Git root, making
        # the repository-level configuration authoritative.
        env_file=_ENV_FILES,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Backend selection -------------------------------------------------
    LLM_BACKEND: Backend = Field(default=Backend.OPENAI)

    # --- Backend credentials ------------------------------------------------
    # Preferred: set LLM_BACKEND_API_KEY to the key for whatever backend
    # is active.  Falls back to the conventional env var for the active
    # backend (OPENAI_API_KEY, OPENROUTER_API_KEY, ANTHROPIC_API_KEY) so
    # existing .env files keep working.
    LLM_BACKEND_API_KEY: Optional[str] = Field(default=None)

    # Conventional per-provider keys — used as fallback only.
    OPENAI_API_KEY: Optional[str] = Field(default=None)
    OPENROUTER_API_KEY: Optional[str] = Field(default=None)
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None)

    # Course-level Agnes credential. When present with the default OpenAI
    # backend, it configures the OpenAI-compatible Agnes endpoint directly.
    AGNES_API_KEY: Optional[str] = Field(default=None)

    # Override the base URL for the backend. Required for "localhost"
    # (e.g. http://localhost:8000/v1 for vLLM, llama.cpp, LM Studio, Ollama).
    # For other backends this overrides the provider's default URL.
    LLM_BACKEND_BASE_URL: Optional[str] = Field(default=None)

    # Optional: site URL and app name shown on OpenRouter's leaderboards.
    # Ignored by other backends.
    LLM_BACKEND_SITE_URL: Optional[str] = Field(default=None)
    LLM_BACKEND_APP_NAME: Optional[str] = Field(default=None)

    # --- Client overrides --------------------------------------------------
    OPENAI_TIMEOUT: Optional[float] = Field(default=None)
    OPENAI_MAX_RETRIES: Optional[int] = Field(default=None)

    # --- Model selection ---------------------------------------------------
    LLM_MODEL: str = Field(default="gpt-4o-mini")

    # --- Web search (Tavily) -----------------------------------------------
    TAVILY_API_KEY: Optional[str] = Field(default=None)

    # --- Session persistence -----------------------------------------------
    SESSIONS_DIR: str = Field(default=".minimal_agent/sessions")

    @model_validator(mode="after")
    def _resolve_api_key(self) -> "Settings":
        """If LLM_BACKEND_API_KEY isn't set, fall back to the
        conventional env var for the active backend."""
        if self.LLM_BACKEND_API_KEY is None:
            fallback_field = _BACKEND_FALLBACK_KEYS[self.LLM_BACKEND]
            fallback_value = getattr(self, fallback_field, None)
            if fallback_value is not None:
                self.LLM_BACKEND_API_KEY = fallback_value
            elif self.LLM_BACKEND == Backend.OPENAI and self.AGNES_API_KEY:
                self.LLM_BACKEND_API_KEY = self.AGNES_API_KEY
                if self.LLM_BACKEND_BASE_URL is None:
                    self.LLM_BACKEND_BASE_URL = "https://apihub.agnes-ai.com/v1"
                if "LLM_MODEL" not in self.model_fields_set:
                    self.LLM_MODEL = "Agnes-2.5-Flash"
        if self.LLM_BACKEND == Backend.LOCALHOST and not self.LLM_BACKEND_BASE_URL:
            raise ValueError(
                "LLM_BACKEND_BASE_URL is required when LLM_BACKEND='localhost'"
            )
        return self


settings = Settings()
