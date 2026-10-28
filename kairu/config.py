"""Kairu settings from config.yaml: the voice and research switches, where Guardian keeps its files, and protection.

A missing file means the defaults: voice and research off, protection off. A file with a mistake in
it is refused rather than guessed at.

protect.enabled: Guardian starts its monitors (protect.watch) by itself when it starts and after a
resume, and again after a crash. They check deadlines every check_seconds and Gmail every
gmail_seconds. Off, the monitors run only when you start them (`kairu protect start`).
"""

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "config.yaml"
FEATURES = ("voice", "research")


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    voice_enabled: bool
    research_enabled: bool
    policy_path: Path
    data_dir: Path
    anchor_path: Path | None = None  # None: audit.anchor in data_dir
    protect_enabled: bool = False
    protect_check_seconds: float = 60
    protect_gmail_seconds: float = 120

    def feature_enabled(self, feature: str) -> bool:
        return {"voice": self.voice_enabled, "research": self.research_enabled}.get(feature, False)


def config_path() -> Path:
    """config.yaml at the project root, or the file named by KAIRU_CONFIG."""
    return Path(os.environ.get("KAIRU_CONFIG", DEFAULT_CONFIG))


def load(path: Path | None = None) -> Config:
    path = Path(path or config_path())
    raw = {}
    if path.exists():
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ConfigError(f"{path}: expected sections voice, research, guardian and protect")
    unknown = set(raw) - {*FEATURES, "guardian", "protect"}
    if unknown:
        raise ConfigError(f"{path}: unknown section(s) {', '.join(sorted(unknown))}")

    switches = {}
    for feature in FEATURES:
        section = raw.get(feature) or {}
        enabled = section.get("enabled", False) if isinstance(section, dict) else None
        if not isinstance(enabled, bool):
            raise ConfigError(f"{path}: {feature}.enabled must be true or false")
        switches[feature] = enabled

    guardian = raw.get("guardian") or {}
    if not isinstance(guardian, dict):
        raise ConfigError(f"{path}: guardian must be a section")
    protect = raw.get("protect") or {}
    if not isinstance(protect, dict) or set(protect) - {"enabled", "check_seconds", "gmail_seconds"}:
        raise ConfigError(f"{path}: protect takes only enabled, check_seconds and gmail_seconds")
    if not isinstance(protect.get("enabled", False), bool):
        raise ConfigError(f"{path}: protect.enabled must be true or false")
    every = {}
    for name, default in (("check_seconds", 60), ("gmail_seconds", 120)):
        value = protect.get(name, default)
        if type(value) not in (int, float) or not 0 < value <= 3600:
            raise ConfigError(f"{path}: protect.{name} must be a number of seconds from 1 to 3600")
        every[name] = float(value)
    base = path.resolve().parent
    return Config(
        voice_enabled=switches["voice"],
        research_enabled=switches["research"],
        policy_path=base / guardian.get("policy", "policy.yaml"),
        data_dir=base / guardian.get("data_dir", "data"),
        anchor_path=base / guardian["anchor"] if guardian.get("anchor") else None,
        protect_enabled=protect.get("enabled", False),
        protect_check_seconds=every["check_seconds"],
        protect_gmail_seconds=every["gmail_seconds"],
    )
