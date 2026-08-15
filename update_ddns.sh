#!/bin/bash
set -u

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="${SCRIPT_DIR}"
DOTENV_PATH="${REPO_DIR}/.env"
LOG_PATH="${REPO_DIR}/ddns_update.log"
VENV_PATH="${REPO_DIR}/venv/bin/activate"

if [ ! -f "${DOTENV_PATH}" ]; then
  echo "Missing .env file at ${DOTENV_PATH}" >> "${LOG_PATH}" 2>&1
  exit 1
fi

if [ ! -f "${VENV_PATH}" ]; then
  echo "Missing Python virtual environment at ${VENV_PATH}" >> "${LOG_PATH}" 2>&1
  exit 1
fi

cd "${REPO_DIR}"
# shellcheck disable=SC1090
source "${VENV_PATH}"

/usr/bin/env python3 app.py >> "${LOG_PATH}" 2>&1

# shellcheck disable=SC1091
deactivate 2>/dev/null || true