# LanternScope V1.0

## Install on Ubuntu

The v1.0.0 release includes an Ubuntu 26.04 amd64 `.deb` package. The GitHub Actions workflow also targets Ubuntu 24.04. See [installation](docs/installation.md) for the local APT install command, startup instructions and supported versions. A bare `apt install lanternscope` requires a separately configured APT repository.

A local, read-only server monitoring implementation with a responsive React dashboard, native Android screens and a FastAPI API. The current build does not provide remote administration. Do not expose it on a network.

## Included

- Live OS identity, CPU, memory, swap, uptime, filesystem and network measurements.
- Linux distribution identification from /etc/os-release, with kernel information kept separate.
- Read-only Docker container inventory, statistics, projects, images, networks and volumes when available.
- Configurable application grouping and Docker-reported health transitions.
- Dashboard, system, operating system, storage, network, application, Docker, notification and settings views.
- Native Jetpack Compose dashboard, system, application, storage, network, alert history and connection settings.
- OpenAPI schema in docs/openapi.json and interactive API documentation at /docs.
- Persistent resource history sampled every 30 seconds, retained for seven days.
- Configurable CPU, memory, disk and temperature thresholds with alert transitions.
- Read-only systemd service inventory on Linux when available.
- Android alert history and optional notifications while the app is visible.

## Open on Windows

Double-click **Start LanternScope.cmd** to start the local dashboard and open it in your browser. The Python environment and web build must already exist.

## Local development

Install Python 3.11 or newer and Node.js 20 or newer. From this directory:

    python -m venv .venv

On Windows:

    .\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
    cd web
    npm.cmd ci
    npm.cmd run build
    cd ../backend
    ..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8765

On Linux, use .venv/bin/python in place of .venv/Scripts/python.exe. The dashboard is available at http://127.0.0.1:8765 after the web build. API docs are at http://127.0.0.1:8765/docs.

For web development, run the backend as above and run npm run dev from web in a second terminal. Vite proxies the API to the local backend.

## Tests

From backend:

    ../.venv/Scripts/python.exe -m unittest discover -s tests -v

Use ../.venv/bin/python on Linux. Run npm run build from web to type-check and build the web application.

## Android

Open android in Android Studio using JDK 17 or newer and Android SDK 35. Build the debug variant with Build > Build APK(s), or run gradle :app:assembleDebug using Gradle 8.14. The APK is written to android/app/build/outputs/apk/debug/app-debug.apk.

Install the APK using Android Studio or Android Debug Bridge. The app accepts an HTTPS server address in Settings and refreshes while its screen is active. This project does not configure a reachable HTTPS server. Consequently the native app cannot connect to the default local-only backend as delivered.

## Scope and limitations

The development workspace was Windows. The physical Linux installation, GRUB entries, switch scripts, production containers and services were not available for verification. No existing system configuration was changed.

Host actions, boot switching, service and power control, interactive terminals, log streaming, remote desktop, authentication, deployment and private remote access are not implemented. The app cannot currently meet the requested remote administration objective. Android has a smaller set of views than the web application.

See docs/environment.md for observed environment details and docs/API.md for registry configuration.

See [Revised development status](docs/revised-status.md) for the Linux diagnostic script, interface configuration, validation and remaining limitations.
