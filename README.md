# PythonPlaywrightTest

From the repository root, sync all optional extras and dependency groups, then
activate the virtual environment in your current shell:

```sh
source activate.sh
```

Use `source`, not `sh activate.sh`, so activation affects your current shell.
The script runs `uv sync --all-extras --all-groups` before activation and stops
if syncing fails. Requires `uv` to be installed.
Run `deactivate` to exit the environment.