import os
import yaml
from pathlib import Path

CONFIG_DIR = Path.home() / ".shuju"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
DEFAULT_OUTPUT = Path(__file__).parent / "output"

DEFAULT_CONFIG = {
    "output": {
        "dir": str(DEFAULT_OUTPUT.resolve()),
        "format": "csv",
        "encoding": "utf-8",
    },
    "network": {
        "timeout": 30,
        "retries": 3,
        "proxy": None,
    },
    "cache": {
        "enabled": True,
        "ttl": 3600,
        "dir": str(CONFIG_DIR / "cache"),
    },
    "akshare": {
        "enable_proxy": False,
    },
    "tushare": {
        "token": "",
    },
    "mcp": {
        "tushare_url": "",
    },
}


def load_config():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG.copy()
    with open(CONFIG_FILE, encoding="utf-8") as f:
        user = yaml.safe_load(f) or {}
    cfg = DEFAULT_CONFIG.copy()
    _deep_merge(cfg, user)
    return cfg


def save_config(cfg):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, allow_unicode=True, indent=2)


def _deep_merge(base, override):
    for k, v in override.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            _deep_merge(base[k], v)
        else:
            base[k] = v
