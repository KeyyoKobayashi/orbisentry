# Release process

Versions follow MAJOR.MINOR.PATCH. A patch fixes defects, a minor release adds compatible features, and a major release can change package identity or compatibility.

The CI workflow runs on pushes and pull requests. A version tag triggers a candidate build and checks that the tag matches the backend version. The workflow produces downloadable artifacts and checksums when its jobs succeed.

Publishing a stable GitHub release or an APT repository is a separate step. Do not treat a candidate artifact or a source push as an approved release. Android debug APKs are for testing.
