# Reproducibility

## Pinned environment

- Runtime: CPython **3.14.5**
- Dependencies: exact package versions in `requirements.txt`, including the
  transitive dependencies used by the market-data and validation tooling.
- The GitHub daily workflow uses the same exact Python version and installs
  only from this pinned file.

## Fresh installation

Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Linux/macOS:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
```

The lock specifies package versions but intentionally does not freeze
platform-specific wheel bytes. For a rebuild, use CPython 3.14.5 on the target
platform and install from the pinned requirements. Verify the installation
with `python -m pip freeze` and `python -m pip check`; do not change package
versions without updating this specification and regenerating the freeze
manifest.

The freeze manifest's `environment_hash` is SHA-256 over the runtime identifier
and the exact bytes of `requirements.txt`. It identifies the declared
environment, not a machine-specific virtual environment.
