# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

BirdhouseDDNS (Linux edition) is a single-file CLI DDNS client: `app.py` fetches the current public IP from `api.ipify.org` and PUTs it to a Linode/Akamai DNS record. The project was previously named GoobyDDNS.

`AGENTS.md` holds the binding coding standards (PEP8, Google docstrings, type hints, no single-character variable names, max nesting depth 4, functions under ~60 lines, no recursion, no new dependencies or frameworks unless asked, avoid global state). Read it before writing code.

## Commands

```shell
source venv/bin/activate
pip install -r requirements.txt
cp example_env .env          # then fill in Linode values
python3 ./app.py             # performs a real DNS update against the Linode API

pip install pytest           # pytest is not in requirements.txt
pytest -q                    # all tests
pytest -q tests/test_app.py::test_build_dns_payload_uses_ipv4_and_ttl   # single test
```

There is no linter config; CI only runs `python -m compileall app.py` (CodeQL workflow) and `pytest -q` (release workflow).

## Architecture

- `app.py` flow: `main()` → `load_environment()` (reads `.env` via python-dotenv from the current working directory) → `get_my_wan_ipv4()` → `update_dns_record()`, which calls `validate_environment()` and `build_dns_payload()`, then PUTs to `https://api.linode.com/{LINODE_API_VERSION}/domains/{DOMAIN_RECORD_ID}/records/{SUBDOMAIN_RECORD_ID}`.
- Config is five required env keys (`REQUIRED_ENVIRONMENT_KEYS`). The record type is derived from the IP (`AAAA` if it contains `:`, otherwise `A`), although the IP source only returns IPv4. TTL is the `DNS_TTL_SECONDS` constant.
- It updates unconditionally on every run. It does not compare against the current record, so cron frequency translates directly into API calls.
- `update_ddns.sh` is the cron wrapper. It resolves its own directory, requires `.env` and `venv/`, activates the venv, runs `app.py`, and appends all output to `ddns_update.log`. `app.py` must run with the repo root as the working directory, since `.env` is loaded relatively.
- `tests/test_app.py` loads `app.py` by file path with `importlib` (it is not a package), so tests import it as the `MODULE` object.

## Release

The version and release date live only in `release.ini` (`[release]` section); `app.py`, `README.md`, and `CHANGELOG` deliberately carry no version. The release workflow reads `version` from it with `configparser`. The workflow runs on `v*.*.*` tags, runs pytest, and packages a tarball, so keep the tag in step with `release.ini`. Add changes to the `Unreleased` section of `CHANGELOG`.
