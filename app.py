#!/usr/bin/env python3
"""Update a Linode/Akamai DNS record with the current public IP address."""

import json
import logging
import os
from ipaddress import ip_address
from typing import Any, Mapping

import requests
from dotenv import load_dotenv

VERSION = "1.0.1"
LOGGER = logging.getLogger(__name__)
DEFAULT_TIMEOUT_SECONDS = 10.0
DNS_TTL_SECONDS = 300
REQUIRED_ENVIRONMENT_KEYS = (
    "LINODE_API_VERSION",
    "LINODE_API_KEY",
    "DOMAIN_RECORD_ID",
    "SUBDOMAIN_RECORD_ID",
    "FQDN",
)

def load_environment() -> dict[str, str]:
    """Load configuration values from the local .env file.

    Returns:
        A dictionary with all environment values normalized to strings.
    """
    load_dotenv(dotenv_path=".env")
    environment = {
        "LINODE_API_VERSION": os.getenv("LINODE_API_VERSION", "").strip(),
        "LINODE_API_KEY": os.getenv("LINODE_API_KEY", "").strip(),
        "DOMAIN_RECORD_ID": os.getenv("DOMAIN_RECORD_ID", "").strip(),
        "SUBDOMAIN_RECORD_ID": os.getenv("SUBDOMAIN_RECORD_ID", "").strip(),
        "FQDN": os.getenv("FQDN", "").strip(),
    }
    return environment


def validate_environment(configuration: Mapping[str, Any]) -> bool:
    """Validate that the configuration contains all required DNS values."""
    for key in REQUIRED_ENVIRONMENT_KEYS:
        value = configuration.get(key)
        if value is None or str(value).strip() == "":
            LOGGER.error("Missing configuration value: %s", key)
            return False

    api_version = str(configuration["LINODE_API_VERSION"]).strip()
    if not api_version.startswith("v"):
        LOGGER.error("LINODE_API_VERSION must start with 'v' and be like 'v4'.")
        return False

    fqdn = str(configuration["FQDN"]).strip()
    if fqdn.count(".") < 1:
        LOGGER.error("FQDN must be a valid fully qualified domain name.")
        return False

    return True


def get_my_wan_ipv4(timeout: float = DEFAULT_TIMEOUT_SECONDS) -> str:
    """Fetch the current public IPv4 address from ipify."""
    if timeout < 1.0:
        raise ValueError("Timeout must be at least 1.0 seconds.")

    response = requests.get("https://api.ipify.org?format=json", timeout=timeout)
    if response.status_code != 200:
        raise RuntimeError(f"Failed to retrieve public IP address: {response.status_code}")

    payload = response.json()
    public_ip = payload.get("ip")
    if not public_ip:
        raise RuntimeError("Public IP response did not include an IP address.")

    try:
        ip_address(public_ip)
    except ValueError as exc:
        raise ValueError(f"Received an invalid IP address: {public_ip}") from exc

    return public_ip

def build_dns_payload(target_ip: str, fqdn: str) -> dict[str, Any]:
    """Build the JSON payload used for a Linode DNS record update."""
    try:
        ip_address(target_ip)
    except ValueError as exc:
        raise ValueError(f"Target IP address is invalid: {target_ip}") from exc

    record_type = "AAAA" if ":" in target_ip else "A"
    return {
        "target": target_ip,
        "name": fqdn,
        "type": record_type,
        "ttl": DNS_TTL_SECONDS,
    }

def update_dns_record(my_public_ip: str, configuration: Mapping[str, Any] | None = None) -> None:
    """Update the Linode DNS record for the current public IP address."""
    if configuration is None:
        configuration = load_environment()

    if not validate_environment(configuration):
        raise ValueError("Missing required Linode DNS configuration values.")

    api_version = str(configuration["LINODE_API_VERSION"]).strip()
    domain_record_id = str(configuration["DOMAIN_RECORD_ID"]).strip()
    subdomain_record_id = str(configuration["SUBDOMAIN_RECORD_ID"]).strip()
    fqdn = str(configuration["FQDN"]).strip()
    api_key = str(configuration["LINODE_API_KEY"]).strip()

    payload = build_dns_payload(my_public_ip, fqdn)
    url = (
        f"https://api.linode.com/{api_version}/domains/{domain_record_id}/"
        f"records/{subdomain_record_id}"
    )
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "authorization": f"Bearer {api_key}",
    }

    response = requests.put(url, headers=headers, data=json.dumps(payload), timeout=DEFAULT_TIMEOUT_SECONDS)
    if response.status_code not in {200, 202}:
        raise RuntimeError(
            f"Failed to update DNS record: {response.status_code} {response.text}"
        )

    LOGGER.info("DNS record for %s updated successfully.", fqdn)

def main() -> None:
    """Load configuration, resolve the public IP, and update the DNS record."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    configuration = load_environment()
    my_public_ip = get_my_wan_ipv4(timeout=DEFAULT_TIMEOUT_SECONDS)
    LOGGER.info("Public IP: %s", my_public_ip)
    update_dns_record(my_public_ip, configuration)

if __name__ == "__main__":
    main()
