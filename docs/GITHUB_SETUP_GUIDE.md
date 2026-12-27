# GitHub setup guide

The existing repository is [KeyyoKobayashi/orbisentry](https://github.com/KeyyoKobayashi/orbisentry). It is private and its default branch is `main`. The local Orbisentry changes have not been pushed.

## Account and repository

If you are new to GitHub, visit https://github.com and use the registration page. Verify your email using the message GitHub sends. Account protection and recovery are managed through GitHub's account settings.

To create a separate repository, use **New repository** from the GitHub menu. Enter `orbisentry` and a description such as “Local server monitoring dashboard.” Choose Private for a restricted source repository or Public to make source visible to everyone. The current project already has a repository, so creating another is unnecessary.

## Windows development

Install Git for Windows and GitHub CLI from their official project sites if missing. Check that `git --version` and `gh --version` work. Use GitHub's official CLI documentation for browser-based sign-in.

Verify the project directory before running commands.

    Set-Location (Join-Path $env:USERPROFILE 'OneDrive\Desktop\S10\keydeck-control')
    git status
    git remote -v

`git status` shows local changes. `git add` selects changes for a commit. `git commit` records them locally. `git push` sends commits to the remote. `git pull` brings remote changes into the local branch. `git tag` names a commit.

The existing `origin` points to the renamed repository. For a new checkout, use GitHub's Clone button to copy the URL. A separate local repository without a remote can use `git remote add origin` followed by that URL.

## Publishing changes

Complete your independent review before publishing. Inspect `git status` and `git diff`, stage only intended files and commit them. Push with `git push origin main` when ready.

If the remote contains an initial README and the local history is separate, clone the remote into a new directory and copy the intended source files into that checkout. Review changes before committing. Avoid force-pushing.

## Builds and releases

Open **Actions** to see builds and failed jobs. Open **Releases** for version notes and downloads. A source push runs CI. A version tag builds a candidate artifact when CI succeeds. The workflow does not automatically publish a stable release or an APT repository.

Use **Issues** for ordinary bugs and a pull request for documentation changes. GitHub Pages publication is not configured in this candidate.
