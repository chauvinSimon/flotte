from pathlib import Path

project_root = Path(__file__).parent.parent.parent.parent

config_path = project_root / "config.yaml"
assert config_path.exists(), f"config file not found at {config_path}"

media_dir = project_root / "media"
media_dir.mkdir(exist_ok=True)