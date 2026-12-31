"""Error messages for the setup mistakes beginners make. No network, no database."""
import pytest

from filipides import crypto, db


class _Conn:
    def __init__(self, row):
        self.row = row

    def execute(self, *_args):
        return self

    def fetchone(self):
        return self.row


def test_wrong_encryption_key_is_not_reported_as_missing_session(monkeypatch):
    monkeypatch.setenv("ENCRYPTION_KEY", crypto.generate_key())
    token = crypto.encrypt("secret-token")
    monkeypatch.setenv("ENCRYPTION_KEY", crypto.generate_key())
    with pytest.raises(RuntimeError, match="cannot be decrypted"):
        db.load_garmin_token(_Conn({"token_enc": token}), "user")


def test_malformed_encryption_key_is_explained(monkeypatch):
    monkeypatch.setenv("ENCRYPTION_KEY", "not-a-key")
    with pytest.raises(RuntimeError, match="not a valid key"):
        crypto.encrypt("x")
    with pytest.raises(RuntimeError, match="not a valid key"):
        crypto.decrypt("x")


def test_no_stored_session_returns_none():
    assert db.load_garmin_token(_Conn(None), "user") is None


@pytest.mark.parametrize("url", [
    "OnlyThePassword",
    '"postgresql://a:b@host:5432/postgres"',
    "postgresql://postgres.ref:[YOUR-PASSWORD]@host:5432/postgres",
    "postgresql://postgres.ref:pa#ss@host:5432/postgres",
    "postgresql://postgres.ref:pa/ss@host:5432/postgres",
    "postgresql://postgres.ref:12#ss@host:5432/postgres",
    "postgresql://postgres.ref:12?ss@host:5432/postgres",
    "postgresql://postgres.ref:pass@:5432/postgres",
])
def test_bad_database_url_is_explained_without_leaking_it(url):
    with pytest.raises(RuntimeError, match="not a valid connection string") as exc:
        db._connect_kwargs(url)
    assert url not in str(exc.value)


def test_good_database_url():
    kwargs = db._connect_kwargs("postgresql://postgres.ref:p%40ss@host:5432/postgres")
    assert (kwargs["host"], kwargs["port"], kwargs["password"]) == ("host", 5432, "p@ss")


def test_untouched_example_url_is_explained():
    with pytest.raises(RuntimeError, match="still the example"):
        db._connect_kwargs("postgresql://postgres.<project-ref>:<password>@<pooler-host>:5432/postgres")
