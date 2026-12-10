"""Application identity and local workspace paths."""
from pathlib import Path
import sys

APP_NAME = "Application Design & Brief Studio"
APP_VERSION = "0.1.0"
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if getattr(sys, "frozen", False):
    # Keep user-authored work outside the signed/read-only application bundle.
    DATA_ROOT = Path.home() / "Library" / "Application Support" / "Rama ADB Studio"
else:
    DATA_ROOT = PROJECT_ROOT

PROJECTS_DIR = DATA_ROOT / "projects"
EXPORTS_DIR = DATA_ROOT / "exports"

