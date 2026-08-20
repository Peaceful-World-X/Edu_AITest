from pathlib import Path

from minimal_agent.config import Backend, Settings, _discover_env_files


def test_discovers_dotenv_files_through_git_root(
    tmp_path: Path,
    monkeypatch,
) -> None:
    repo = tmp_path / "repo"
    nested = repo / "example" / "agent"
    nested.mkdir(parents=True)
    (repo / ".git").mkdir()
    (repo / ".env").write_text("ROOT=true\n", encoding="utf-8")
    (nested / ".env").write_text("LOCAL=true\n", encoding="utf-8")

    monkeypatch.chdir(nested)
    monkeypatch.delenv("MINIMAL_AGENT_ENV_FILE", raising=False)

    assert _discover_env_files() == (nested / ".env", repo / ".env")


def test_explicit_dotenv_file_overrides_discovery(
    tmp_path: Path,
    monkeypatch,
) -> None:
    env_file = tmp_path / "shared.env"
    monkeypatch.setenv("MINIMAL_AGENT_ENV_FILE", str(env_file))

    assert _discover_env_files() == (env_file.resolve(),)


def test_agnes_key_configures_openai_compatible_backend() -> None:
    config = Settings(_env_file=None, AGNES_API_KEY="test-key")

    assert config.LLM_BACKEND == Backend.OPENAI
    assert config.LLM_BACKEND_API_KEY == "test-key"
    assert config.LLM_BACKEND_BASE_URL == "https://apihub.agnes-ai.com/v1"
    assert config.LLM_MODEL == "Agnes-2.5-Flash"
