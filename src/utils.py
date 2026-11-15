from pathlib import Path

from dotenv import dotenv_values


def get_env_variable(name: str, env_file: Path) -> str:
    if not env_file.is_file():
        raise FileNotFoundError(f"Environment file not found: {env_file}")

    value: str | None = dotenv_values(env_file).get(name)
    if not value:
        raise ValueError(f"{name} is missing or empty in {env_file}")
    return value
