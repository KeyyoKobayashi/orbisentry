# Revised development status

## Implemented

- FastAPI, React/TypeScript PWA and native Kotlin Compose client.
- Distribution identity from /etc/os-release on Linux, separate kernel and boot time.
- Live resource metrics, network interfaces and read-only Tailscale status.
- Read-only GRUB menu titles and switch-command locations when readable.
- Docker and systemd inventory, application grouping and process-name matching.
- Application logs from discovered containers or registered/discovered application services.
- Existing web-interface cards for Cockpit, Portainer and Nextcloud, with operator-configured URLs.
- Persistent resource history, threshold alerts and observed container state transitions.
- Android in-app alert history and optional notifications while the app is visible.

## Linux diagnostic

Run the following from the project directory on LanternScope.

    python3 scripts/diagnose-linux.py > lanternscope-report.json

The script uses standard-library Python and locally available commands. It reports unavailable fields when tools or permissions are missing. It does not execute switching commands or print environment files. Review the report before sharing it because it contains hostnames, addresses, mount paths and application names.

The current project has been built and tested on Windows. The physical Ubuntu/Kali host, its actual GRUB entries, Docker applications and systemd services have not been verified.

## Application and interface configuration

Edit config/applications.json with exact container, Compose project, systemd unit or process names from the observed inventory. Process-name matching cannot identify a bot running under a generic interpreter without an explicit matching name. Process-only applications have no managed log source unless registered as a systemd service or container.

Edit config/interfaces.json to add existing web URLs after confirming them on your host. For example, the following is illustrative.

    {
      "links": [
        {"kind": "cockpit", "url": "https://example.test:9090"},
        {"kind": "portainer", "url": "https://example.test:9443"},
        {"kind": "nextcloud", "url": "https://example.test"}
      ]
    }

Supported kinds are cockpit, portainer and nextcloud. The dashboard opens the configured URL in the system browser. The existing service handles its own login. The example addresses are not discovered services and are not installed as defaults.

## Tailscale visibility

The Network page reads the local Tailscale status when the executable is available. It displays the reported state, addresses and DNS name. The project does not configure remote connectivity. The local development server is bound to 127.0.0.1 and is not accessible from a phone.

## Logs

The web Logs page follows the latest 200 lines by refreshing every five seconds. Android can open logs from an application card. Logs may contain sensitive application data. The dashboard does not provide an interactive terminal or execute host commands supplied by a user.

## Validation and remaining limitations

Backend unit tests cover distribution parsing, history, inventory, discovery and log-source selection. Web production and Android debug builds are tested on Windows. HTTP and WebSocket smoke tests run against a local backend. Linux-specific behavior requires testing on the actual host.

Privileged administration, SSH terminal integration and remote-access setup are not implemented. The Ubuntu package installs a local user service, as described in [installation](installation.md). No production service, GRUB configuration or disk layout was changed. Android requires an already available HTTPS backend address and cannot connect to the default localhost-only development server.
