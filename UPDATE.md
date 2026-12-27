# Updates

This development candidate has no published APT repository. A package can be upgraded by installing a newer compatible local `.deb` with APT.

    sudo apt install ./path-to-newer-package.deb

Package configuration files are registered as conffiles. User history is stored outside the package directory. Verify the version with `orbisentry --version`.

When an APT repository becomes available, normal package-manager updates can use `sudo apt update` and `sudo apt install --only-upgrade orbisentry`. No automatic update mechanism is enabled by this project.
