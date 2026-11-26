"""backend/tests/test_airgap_egress_guard.py — Zero-egress network isolation unit tests."""

import pytest
from app.gateway.egress_guard import assert_local, is_local_or_private_host, ExternalEgressError


def test_loopback_and_localhost_allowed():
    safe, reason = is_local_or_private_host("http://localhost:11434")
    assert safe is True
    assert_local("http://127.0.0.1:11434")
    assert_local("http://0.0.0.0:8096")


def test_rfc1918_private_lan_allowed():
    safe_10, _ = is_local_or_private_host("http://10.0.0.50:8000")
    safe_192, _ = is_local_or_private_host("http://192.168.1.100:11434")
    assert safe_10 is True
    assert safe_192 is True


def test_cloud_openai_egress_blocked():
    with pytest.raises(ExternalEgressError) as exc_info:
        assert_local("https://api.openai.com/v1/chat/completions")
    assert "api.openai.com" in str(exc_info.value)


def test_cloud_anthropic_egress_blocked():
    with pytest.raises(ExternalEgressError) as exc_info:
        assert_local("https://api.anthropic.com/v1/messages")
    assert "api.anthropic.com" in str(exc_info.value)


def test_public_internet_ip_egress_blocked():
    safe, reason = is_local_or_private_host("http://8.8.8.8:53")
    assert safe is False
    with pytest.raises(ExternalEgressError):
        assert_local("http://142.250.190.46")


def test_unrecognized_domain_blocked():
    safe, reason = is_local_or_private_host("https://malicious-external-proxy.xyz")
    assert safe is False
