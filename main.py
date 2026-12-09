"""CyberGuard - Security Log Analyzer (versão terminal).

Fluxo: gerar/ler logs -> analisar por IP -> alertas -> relatórios.
Segurança DEFENSIVA (Blue Team) com dados 100% fictícios.
"""
from generate_logs import generate_logs, LOG_FILE
from analyzer import (read_events, analyze_ips, build_summary,
                      WINDOW_MINUTES, LOW_THRESHOLD, MEDIUM_THRESHOLD, HIGH_THRESHOLD)
from report import save_alerts_csv, save_alerts_json, save_summary_json

RISK_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}                 # ordem de exibição
RISK_LABELS = {"HIGH": "ALTO", "MEDIUM": "MÉDIO", "LOW": "BAIXO"}  # tradução


def print_line():
    print("=" * 78)


def print_alerts(alerts):
    """Mostra a tabela de alertas no terminal."""
    header = f"{'RISCO':<8}{'IP':<17}{'FALHAS/JANELA':<15}{'FALHAS':<8}{'USUÁRIOS':<10}{'SUCESSO APÓS'}"
    print(header)
    print("-" * 78)
    for alert in alerts:
        after = "SIM" if alert["success_after_failures"] else "não"
        print(f"{RISK_LABELS[alert['risk']]:<8}{alert['ip']:<17}"
              f"{alert['max_failures_in_window']:<15}{alert['failed_logins']:<8}"
              f"{alert['usernames_tried']:<10}{after}")
    print()
    for alert in alerts:
        print(f"- {alert['ip']}: {alert['explanation']}")


def main():
    print_line()
    print("CyberGuard - Security Log Analyzer (dados fictícios)")
    print_line()

    if not LOG_FILE.exists():  # primeira execução: cria os logs de exemplo
        total = generate_logs()
        print(f"Logs fictícios gerados: {total} eventos.")

    events = read_events(LOG_FILE)
    results = analyze_ips(events)
    summary = build_summary(events, results)

    # Só entram na lista os IPs com algum nível de risco
    alerts = []
    for result in results:
        if result["risk"] != "NONE":
            alerts.append(result)
    alerts = sorted(alerts, key=lambda a: (RISK_ORDER[a["risk"]], -a["max_failures_in_window"]))

    print(f"Eventos analisados: {summary['total_events']} "
          f"({summary['successful_logins']} sucessos, {summary['failed_logins']} falhas)")
    print(f"IPs distintos: {summary['unique_ips']}")
    print(f"Regras: janela de {WINDOW_MINUTES} min | baixo >= {LOW_THRESHOLD} | "
          f"médio >= {MEDIUM_THRESHOLD} | alto >= {HIGH_THRESHOLD} falhas")
    print_line()
    print(f"ALERTAS: {summary['alerts_high']} alto, "
          f"{summary['alerts_medium']} médio, {summary['alerts_low']} baixo")
    print_line()
    print_alerts(alerts)

    save_alerts_csv(alerts)
    save_alerts_json(alerts)
    save_summary_json(summary)
    print_line()
    print("Relatórios salvos na pasta reports/ (alerts.csv, alerts.json, summary.json)")
    print("Lembrete: alerta = atividade SUSPEITA, não ataque confirmado.")


if __name__ == "__main__":
    main()
