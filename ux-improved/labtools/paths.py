"""Пути учебного комплекта, независимые от текущей папки терминала."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
CONFIG_NAME = "data/report.json"
REPORT_NAME = "results/REPORT.md"
RECEIPT_NAME = "results/submission.json"
