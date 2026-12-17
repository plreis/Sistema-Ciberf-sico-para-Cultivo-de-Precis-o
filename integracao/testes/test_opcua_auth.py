from integracao.gateway.opcua_server import PasswordUserManager


def test_opcua_password_manager_rejects_anonymous(monkeypatch):
    monkeypatch.setenv("SCCP_OPC_OPERATOR_PASSWORD", "secret")
    manager = PasswordUserManager()

    assert manager.get_user(None) is None
    assert manager.get_user(None, "operador", "wrong") is None
    assert manager.get_user(None, "operador", "secret") is not None
