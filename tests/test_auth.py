# tests/test_auth.py
import pytest
from src.auth import AuthenticationManager, AuthError


def test_valid_credentials(tmp_path, monkeypatch):
    users_file = tmp_path / "users.json"
    auth = AuthenticationManager(users_file=str(users_file))

    # default admin created: admin/admin123
    session = auth.authenticate("admin", "admin123")
    assert session.is_authenticated
    assert session.username == "admin"


def test_invalid_credentials(tmp_path):
    users_file = tmp_path / "users.json"
    auth = AuthenticationManager(users_file=str(users_file))

    with pytest.raises(AuthError):
        auth.authenticate("admin", "wrong_password")


def test_session_lifecycle(tmp_path):
    from streamlit.runtime.scriptrunner import get_script_run_ctx

    # NOTE: In real Streamlit environment, session state is different.
    # Here we just test logic roughly; full integration covered elsewhere.

    users_file = tmp_path / "users.json"
    auth = AuthenticationManager(users_file=str(users_file))

    # Simulate login
    session = auth.authenticate("admin", "admin123")
    assert auth.is_authenticated()

    # Logout
    auth.logout()
    assert not auth.is_authenticated()
