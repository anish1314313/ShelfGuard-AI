from backend.app.config import Settings


def test_settings_default_to_local_sqlite(monkeypatch) -> None:
    monkeypatch.delenv("APP_NAME", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_name == "ShelfGuard AI API"
    assert settings.app_env == "development"
    assert settings.database_url == "sqlite:///./shelfguard.db"


def test_settings_read_environment_variables(monkeypatch, tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'configured.db'}"
    monkeypatch.setenv("APP_NAME", "Test ShelfGuard API")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DATABASE_URL", database_url)

    settings = Settings(_env_file=None)

    assert settings.app_name == "Test ShelfGuard API"
    assert settings.app_env == "testing"
    assert settings.database_url == database_url


def test_settings_read_dotenv_file(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("APP_NAME", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "APP_NAME=Dotenv ShelfGuard API\nAPP_ENV=testing\n"
        "DATABASE_URL=sqlite:///./dotenv.db\n",
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.app_name == "Dotenv ShelfGuard API"
    assert settings.app_env == "testing"
    assert settings.database_url == "sqlite:///./dotenv.db"
