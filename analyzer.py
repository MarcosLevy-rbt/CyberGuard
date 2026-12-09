"""Lê os logs, agrupa por IP e classifica o risco de cada IP."""
import csv
from datetime import datetime, timedelta

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"

# Regras configuráveis (thresholds = limites)
WINDOW_MINUTES = 10     # janela de tempo analisada
LOW_THRESHOLD = 3       # 3 a 4 falhas na janela  -> risco BAIXO
MEDIUM_THRESHOLD = 5    # 5 a 9 falhas na janela  -> risco MÉDIO
HIGH_THRESHOLD = 10     # 10 ou mais falhas       -> risco ALTO


def read_events(file_path):
    """Lê o CSV e devolve uma lista de dicionários (um por evento)."""
    events = []
    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)  # cada linha vira um dicionário
        for row in reader:
            row["timestamp"] = datetime.strptime(row["timestamp"], TIME_FORMAT)
            events.append(row)
    return events


def group_by_ip(events):
    """Agrupa os eventos por IP: {"10.0.0.8": [evento, evento], ...}"""
    events_by_ip = {}
    for event in events:
        ip = event["ip"]
        if ip not in events_by_ip:
            events_by_ip[ip] = []
        events_by_ip[ip].append(event)
    return events_by_ip


def max_failures_in_window(failure_times, window_minutes=WINDOW_MINUTES):
    """Maior número de falhas dentro de qualquer janela de tempo.

    Técnica da "janela deslizante": dois marcadores (start e end) percorrem
    a lista de horários. Se a distância passa do limite, o início avança.
    """
    window = timedelta(minutes=window_minutes)
    failure_times = sorted(failure_times)
    best = 0
    start = 0
    for end in range(len(failure_times)):
        while failure_times[end] - failure_times[start] > window:
            start += 1
        best = max(best, end - start + 1)
    return best


def classify_risk(max_failures, success_after_failures):
    """Converte os números em um nível de risco (classify = classificar)."""
    if max_failures >= HIGH_THRESHOLD:
        return "HIGH"
    if max_failures >= MEDIUM_THRESHOLD:
        if success_after_failures:
            return "HIGH"  # falhou muito e depois entrou: mais grave
        return "MEDIUM"
    if max_failures >= LOW_THRESHOLD:
        return "LOW"
    return "NONE"


def explain_risk(risk, max_failures, success_after_failures):
    """Texto curto explicando POR QUE o alerta foi gerado."""
    if risk == "HIGH" and success_after_failures:
        return (f"{max_failures} falhas na janela seguidas de login com sucesso: "
                "possível senha descoberta. Investigar.")
    if risk == "HIGH":
        return (f"{max_failures} falhas na janela: padrão compatível com "
                "força bruta. Investigar.")
    if risk == "MEDIUM":
        return f"{max_failures} falhas na janela: atividade suspeita. Monitorar."
    if risk == "LOW":
        return (f"{max_failures} falhas na janela: pode ser só erro de digitação "
                "(possível falso positivo).")
    return "Sem alerta."


def analyze_ips(events):
    """Analisa cada IP e devolve uma lista de resultados (dicionários)."""
    results = []
    for ip, ip_events in group_by_ip(events).items():
        failure_times = []
        success_times = []
        usernames_tried = set()  # set = conjunto (sem repetidos)
        for event in ip_events:
            if event["status"] == "FAILED":
                failure_times.append(event["timestamp"])
                usernames_tried.add(event["username"])
            else:
                success_times.append(event["timestamp"])

        max_failures = max_failures_in_window(failure_times)

        success_after = False
        if failure_times:
            first_failure = min(failure_times)
            for success_time in success_times:
                if success_time > first_failure:
                    success_after = True

        risk = classify_risk(max_failures, success_after)
        results.append({
            "ip": ip,
            "total_events": len(ip_events),
            "failed_logins": len(failure_times),
            "successful_logins": len(success_times),
            "max_failures_in_window": max_failures,
            "usernames_tried": len(usernames_tried),
            "success_after_failures": success_after,
            "risk": risk,
            "explanation": explain_risk(risk, max_failures, success_after),
        })
    return results


def build_summary(events, results):
    """Resumo geral dos eventos analisados."""
    summary = {
        "total_events": len(events),
        "failed_logins": 0,
        "successful_logins": 0,
        "unique_ips": len(results),
        "alerts_high": 0,
        "alerts_medium": 0,
        "alerts_low": 0,
    }
    for event in events:
        if event["status"] == "FAILED":
            summary["failed_logins"] += 1
        else:
            summary["successful_logins"] += 1
    for result in results:
        if result["risk"] == "HIGH":
            summary["alerts_high"] += 1
        elif result["risk"] == "MEDIUM":
            summary["alerts_medium"] += 1
        elif result["risk"] == "LOW":
            summary["alerts_low"] += 1
    return summary
