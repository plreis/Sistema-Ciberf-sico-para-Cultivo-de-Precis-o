from integracao.gateway.dashboard import PAGE


def test_dashboard_page_contains_read_only_panels():
    assert "SCCP — Dashboard IIoT" in PAGE
    assert "Solo" in PAGE
    assert "Alarmes" in PAGE
    assert "EventSource('/events')" in PAGE
