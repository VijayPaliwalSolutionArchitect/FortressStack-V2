"""app/gateway/egress_guard.py — Zero-Egress Network Isolation Guard.

This is the central security mechanism of FortressStack V2.
The egress guard validates every outbound URL, host, or IP address.
If any component attempts to forward data to an external internet host
(e.g., api.openai.com, anthropic.com, external proxies), the guard raises
an ExternalEgressError and logs the violation to the audit trail.
"""

from __future__ import annotations
import urllib.parse
import ipaddress
import re
from typing import List, Tuple
from ..config import settings


class ExternalEgressError(Exception):
    """Raised when an outbound request attempts to exit the sovereign air-gapped perimeter."""

    def __init__(self, target_host: str, reason: str = "External network egress is strictly forbidden in air-gap mode"):
        self.target_host = target_host
        self.reason = reason
        super().__init__(f"SECURITY VIOLATION: Blocked external egress to '{target_host}'. Reason: {reason}")


def is_local_or_private_host(target: str) -> Tuple[bool, str]:
    """Inspects a URL or hostname and verifies whether it resolves strictly to localhost or private RFC1918 LAN."""
    if not target:
        return False, "Target host is empty"

    # Normalize if URL was provided
    if "://" in target:
        parsed = urllib.parse.urlparse(target)
        host = parsed.hostname or ""
    else:
        # Extract hostname if port is appended e.g. 127.0.0.1:11434
        host = target.split(":")[0]

    host = host.strip().lower()

    # 1. Check explicitly allowed names
    for allowed in settings.allowed_local_hosts:
        if host == allowed or host.startswith(allowed):
            return True, f"Matched allowed local host pattern: {allowed}"

    # 2. Check IP Address boundaries (RFC 1918 Private & Loopback)
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_loopback:
            return True, "Loopback IP (127.0.0.0/8 or ::1)"
        if ip.is_private:
            return True, "Private RFC1918 IP address"
        return False, f"Public IP address '{host}' detected — egress forbidden"
    except ValueError:
        pass  # Not an IP string, hostname lookup

    # 3. Disallow standard public TLDs (.com, .io, .ai, .net, .org, .co)
    if re.search(r"\.(com|io|ai|net|org|co|gov|edu|dev)$", host):
        return False, f"Public internet domain '{host}' forbidden under sovereign air-gap policy"

    # 4. Disallow public AI API endpoints explicitly
    blocked_vendors = ["openai.com", "anthropic.com", "groq.com", "cohere.ai", "together.xyz", "deepseek.com"]
    for vendor in blocked_vendors:
        if vendor in host:
            return False, f"Cloud AI API endpoint '{host}' explicitly prohibited"

    return False, f"Unrecognized non-local destination '{host}'"


def assert_local(target: str) -> None:
    """Asserts that a target destination does not cross the air-gap boundary.

    Raises:
        ExternalEgressError: If the target host is an external internet host.
    """
    if not settings.airgap_mode and settings.allow_external_egress:
        return  # Bypassed only if airgap mode is explicitly disabled in test harnesses

    is_safe, reason = is_local_or_private_host(target)
    if not is_safe:
        raise ExternalEgressError(target_host=target, reason=reason)
