# Lab Kit installers

Built by `tools/build_labkit.py` and the `labkit-build` workflow. Learners never need administrator rights.

Ubuntu: unpack `lil-labkit-<v>-ubuntu.tar.gz`, run `bash install.sh`. Uses the system Python 3.10+; installs to `~/.local/share/lil/labkit` and `~/.local/bin/lil-check`.

Windows 10/11: unzip `lil-labkit-<v>-windows-x64.zip`, double-click `install.cmd`. Ships Python's official embeddable package (pinned version and SHA-256 in the workflow), so nothing else is needed; installs to `%LOCALAPPDATA%\LIL\labkit` and adds it to the user PATH.

Integrity: each installer checks every file against the kit's `SHA256SUMS` before installing; `lil-check doctor` re-checks the installed checker against `kit.json`. Builds from `main` get a GitHub build-provenance attestation (`gh attestation verify <file> -R legasinstitute/lil-platform`). Publishing kits on the LIL website is a separate, owner-approved step.
