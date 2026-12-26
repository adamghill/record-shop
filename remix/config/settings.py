from pathlib import Path

from dj_lite import sqlite_config
from dj_toml_settings import configure_toml_settings

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASES = {"default": sqlite_config(BASE_DIR)}

# Everything else is in django.toml
configure_toml_settings(data=globals(), base_dir=BASE_DIR)
