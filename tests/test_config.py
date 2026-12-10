from app.config import Settings


def test_admin_ids_are_parsed(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "test-token")
    monkeypatch.setenv("ADMIN_IDS", "1, 2,3")
    settings = Settings(_env_file=None)
    assert settings.admins == [1, 2, 3]
