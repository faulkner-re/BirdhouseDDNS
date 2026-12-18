import importlib.util
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "app.py"
SPEC = importlib.util.spec_from_file_location("birdhouse_ddns_app", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_validate_environment_requires_all_dns_settings():
    data = {
        "LINODE_API_VERSION": "v4",
        "LINODE_API_KEY": "abc",
        "DOMAIN_RECORD_ID": "domain-id",
        "SUBDOMAIN_RECORD_ID": "sub-id",
        "FQDN": "ddns.example.org",
    }
    assert MODULE.validate_environment(data) is True

    missing = dict(data)
    missing.pop("FQDN")
    assert MODULE.validate_environment(missing) is False


def test_build_dns_payload_uses_ipv4_and_ttl():
    payload = MODULE.build_dns_payload("203.0.113.10", "ddns.example.org")

    assert payload["target"] == "203.0.113.10"
    assert payload["type"] == "A"
    assert payload["ttl"] == 300
    assert payload["name"] == "ddns.example.org"


def test_get_my_wan_ipv4_uses_timeout_and_raises():
    with pytest.raises(ValueError):
        MODULE.get_my_wan_ipv4(timeout=0.0)
