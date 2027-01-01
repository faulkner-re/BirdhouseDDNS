# BirdhouseDDNS

BirdhouseDDNS Linux Edition for Akamai/Linode DNS updates.

## Overview

This script checks the current public IPv4 address and updates the configured Linode/Akamai DNS record. It is designed for a Linux runtime, but it can be developed on Windows with a local virtual environment.

## Required configuration

Create a `.env` file in the project root using the values required by the application:

```dotenv
LINODE_API_VERSION=v4
LINODE_API_KEY=your_api_key
DOMAIN_RECORD_ID=your_domain_record_id
SUBDOMAIN_RECORD_ID=your_subdomain_record_id
FQDN=ddns.example.org
```

The application validates all of these fields before sending a DNS update.

## Linux production setup

```bash
cd /path/to/your/project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp example_env .env
# Update .env with your Linode API values
python3 app.py
```

The update script automatically resolves the repo directory from its own location, so you normally do not need to edit the path inside `update_ddns.sh`.

### Schedule with cron

```bash
crontab -e
*/15 * * * * /path/to/your/project/update_ddns.sh
```

The script writes output to `ddns_update.log` in the project root.

## Windows development setup

Use the project locally on Windows using a virtual environment:

### PowerShell

```powershell
cd C:\path\to\project
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .\example_env .\.env
# Update .env with your Linode API values
python .\app.py
```

### Command Prompt

```cmd
cd C:\path\to\project
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
copy example_env .env
# Update .env with your Linode API values
python app.py
```

## Notes

- This project is intended for a Linux runtime in production.
- Windows support is for development and testing only.
- The script expects a valid FQDN and a valid Linode API configuration before making any changes.
- Do not commit `.env` or virtual environment directories to source control.

Windows users may prefer the Windows-specific project if they want a dedicated Windows-native DDNS tool.

## License

BirdhouseDDNS is source-available under the [MIT License with the Commons Clause](LICENSE). You may use it to update your own DNS records, change it, and share it for free. You may not sell it, or charge others for hosting or supporting it.

Versions released before this change were under the Unlicense, and stay that way.
