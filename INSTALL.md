# Installation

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
