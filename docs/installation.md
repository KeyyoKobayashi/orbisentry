# Installing LanternScope

The v1.0.0 release includes an Ubuntu 26.04 amd64 Debian package for Python 3.14. Download `lanternscope_1.0.0+ubuntu26.04_amd64.deb` from the release.

From the directory containing the package:

    sudo apt install ./lanternscope_1.0.0+ubuntu26.04_amd64.deb

The package includes the web build and Python dependencies. It installs a local launcher and a systemd user unit. The unit is enabled for future user sessions. To start it in an existing session:

    systemctl --user daemon-reload
    systemctl --user start lanternscope

Open http://127.0.0.1:8765 on that machine. The user service requires a running user session. Alternatively, run `lanternscope` in a terminal for a foreground instance.

Configuration lives in `/etc/lanternscope`. Monitoring history is stored in the user's data directory. The application binds to the local machine.

## Package distribution limitations

GitHub source hosting and Actions artifacts do not register an APT repository. A bare `sudo apt install lanternscope` requires an APT repository already configured on the machine. This project currently supplies a downloadable `.deb` and does not publish an APT repository.

The release targets Ubuntu 26.04 amd64 with Python 3.14. The build workflow also targets Ubuntu 24.04 amd64 with Python 3.12. Other Ubuntu versions, Kali, and other architectures need separate builds and validation. The 26.04 package was tested by extracting and running it in WSL. The physical server has not been tested.

## Building locally

On Ubuntu 26.04 amd64 with Python 3.14, pip, Node.js 22 and dpkg-deb available, or Ubuntu 24.04 amd64 with Python 3.12:

    cd web
    npm ci
    npm run build
    cd ..
    python3 packaging/build-deb.py

The output is written to `artifacts/`.
