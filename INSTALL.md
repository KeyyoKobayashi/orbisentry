# Linux setup from Git

Install Git, Python 3 with the `venv` module, Node.js 22.18 or newer, and npm using your preferred distribution tools. Check that they are available.

    git --version
    python3 --version
    python3 -m venv --help
    node --version
    npm --version

Clone the repository and open the setup menu when the setup files are available on GitHub.

    git clone https://github.com/KeyyoKobayashi/orbisentry.git
    cd orbisentry
    bash setup

For an existing checkout, open its root directory and run `bash setup`. Choose **1** to install project dependencies and build the dashboard. Choose **2** to start it and enter a local port, or press Enter for 8765. Open the displayed loopback address on the same machine. Press Ctrl+C to stop the dashboard.

The launcher checks the selected port before starting. If it is already in use, choose another port. The launcher binds to `127.0.0.1` and does not configure network or Tailscale access.

The menu also offers a dashboard rebuild, tests and setup status. It runs as your current user and keeps the Python environment and web build in the checkout. It does not install a system service or configure a package repository. Some monitoring features depend on tools available on the host.

Individual commands are available for automation.

    bash setup install
    bash setup start
    bash setup start 9000
    bash setup build
    bash setup test
    bash setup status

Ubuntu is the primary Linux target. The checkout workflow is intended for other Linux distributions with the same prerequisites. Distribution-specific installation and service behavior remain unverified.

## Optional Debian package

Build the web assets and Debian package on a supported Ubuntu build machine.

    cd web
    npm ci
    npm run build
    cd ..
    python3 packaging/build-deb.py

The build requires Python with pip and `dpkg-deb`. It writes the package to `artifacts/`.

For Ubuntu 26.04 amd64, install the resulting local file.

    sudo apt install ./artifacts/orbisentry_2.0.0+ubuntu26.04_amd64.deb

The package installs application files under `/opt/orbisentry`, configuration under `/etc/orbisentry` and a systemd user unit. It uses the current user's data directory. It does not create a system account or system-wide service.

For an existing user session, start the user service.

    systemctl --user daemon-reload
    systemctl --user start orbisentry
    orbisentry --status
    orbisentry --version

Open http://127.0.0.1:8765 on the same machine. The service is enabled for future user sessions. The `orbisentry` command also runs the dashboard in the foreground.

The package is not available by name from an APT repository. Installation requires the local file. No administrator account is created.

## Moving from LanternScope

Orbisentry is a separate Debian package and user service. If the previous user service is running, stop it before starting Orbisentry because both use port 8765. Keep the previous data directory until you have verified the new installation. The previous user history is normally under `~/.local/share/lanternscope`; Orbisentry uses `~/.local/share/orbisentry`.

The Android application ID remains unchanged. An in-place Android update also requires the same signing identity as the installed app. Debug builds from different machines may not be compatible as updates.
