# Uninstall

Stop the user service before removing the package.

    systemctl --user stop orbisentry
    sudo apt remove orbisentry

The package does not delete the user's monitoring history. Configuration conffiles may remain after removal. Review any remaining data before deciding whether to remove it yourself.
