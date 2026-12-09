"""Exporta alertas e resumo em CSV e JSON (report = relatório)."""
import csv
import json
from datetime import datetime
from pathlib import Path

REPORTS_DIR = Path(__file__).resolve().parent / "reports"


def save_alerts_csv(alerts, file_name="alerts.csv"):
    """Salva os alertas em CSV (abre no Excel)."""
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / file_name
    if not alerts:
        path.write_text("Nenhum alerta gerado\n", encoding="utf-8")
        return path
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(alerts[0].keys()))
        writer.writeheader()
        writer.writerows(alerts)
    return path


def save_alerts_json(alerts, file_name="alerts.json"):
    """Salva os alertas em JSON (formato usado por outros sistemas)."""
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / file_name
    with open(path, "w", encoding="utf-8") as file:
        json.dump(alerts, file, indent=2, ensure_ascii=False)
    return path


def save_summary_json(summary, file_name="summary.json"):
    """Salva o resumo geral com a data/hora da geração."""
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / file_name
    data = dict(summary)
    data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    return path
