from pathlib import Path

from dj_toml_settings import configure_toml_settings

BASE_DIR = Path(__file__).resolve().parent.parent

# The settings are in django.toml
configure_toml_settings(data=globals(), base_dir=BASE_DIR)
