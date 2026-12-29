# Orbisentry

**Your server. Your control center.**

Orbisentry is a local, read-only Linux monitoring dashboard with a React web interface, FastAPI backend and native Kotlin Android client.

## Features

- Live OS, CPU, memory, storage and network measurements
- Docker, Compose, systemd and application inventory
- Read-only application logs and boot-entry discovery
- Historical metrics, configurable thresholds and alert history
- Existing web-interface links and Tailscale status visibility
- Responsive PWA and native Android screens

## Architecture

The backend collects local information and serves the web app, REST API and metrics WebSocket. Both clients use the same API. Historical samples are stored in SQLite.

## Installation

For a Linux Git checkout, run `bash setup` from the project root to open the setup menu. Choose **1** to install Python dependencies, then **2** to start the bundled dashboard. Node.js is optional for frontend development. See [Linux setup](INSTALL.md#linux-setup-from-git) for prerequisites and local port selection.

See [INSTALL.md](INSTALL.md) for the locally built Debian package and [SUPPORTED_DISTRIBUTIONS.md](SUPPORTED_DISTRIBUTIONS.md) for compatibility. A public APT repository has not been published.

The development workspace can also run the web app locally. From the project directory, create a Python virtual environment, install `backend/requirements.txt`, then run `npm ci` and `npm run build` in `web`. On Windows, use `Start Orbisentry.cmd` to launch the dashboard.

The default address is http://127.0.0.1:8765.

## Android

Open `android` in Android Studio and build the debug variant with JDK 17+, SDK 35 and Gradle 8.14. The application ID remains `com.lanternscope.app` for continuity. The app requires an existing HTTPS backend address; the local package does not configure remote access.

## Project links

- [Repository](https://github.com/KeyyoKobayashi/orbisentry)
- [Existing releases](https://github.com/KeyyoKobayashi/orbisentry/releases)
- [GitHub setup guide](docs/GITHUB_SETUP_GUIDE.md)
- [API contract](docs/API.md)
- [Release process](RELEASE_PROCESS.md)

## Development status

Version 2.0.0 is a local development candidate. The existing GitHub v1.0.0 release belongs to the previous product name. The Orbisentry source code is published in this repository; the new Debian package and Android APK have not been published as a release.

The dashboard has no login system and is intended for local use. Privileged host control, SSH integration, remote-access configuration and a signed APT repository are outside the implemented scope. The physical Linux server remains unverified.
