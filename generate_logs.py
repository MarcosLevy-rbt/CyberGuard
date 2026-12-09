"""Gera logs de autenticação FICTÍCIOS para o CyberGuard.

Todos os dados são simulados. Nenhum sistema real é usado.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Pasta onde este arquivo está (BASE_DIR = diretório base). Assim o projeto
# funciona não importa de qual pasta você abra o terminal.
BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "data" / "auth_logs.csv"
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def add_event(events, moment, username, ip, status, country):
    """Adiciona um evento de login (add_event = adicionar evento) à lista."""
    events.append({
        "timestamp": moment.strftime(TIME_FORMAT),  # data/hora vira texto
        "username": username,                        # usuário
        "ip": ip,                                    # endereço IP
        "status": status,                            # SUCCESS ou FAILED
        "country": country,                          # país (fictício)
    })


def generate_logs(file_path=LOG_FILE):
    """Cria o arquivo CSV com vários cenários (generate_logs = gerar logs)."""
    random.seed(42)  # semente fixa: os dados saem sempre iguais
    start = datetime(2026, 12, 1, 8, 0, 0)
    events = []

    # Cenário 1: tráfego normal (só logins com sucesso)
    normal_users = {"ana": "10.0.0.11", "bruno": "10.0.0.12",
                    "diego": "10.0.0.14", "marcos": "10.0.0.8"}
    for username, ip in normal_users.items():
        for _ in range(8):
            moment = start + timedelta(minutes=random.randint(0, 600))
            add_event(events, moment, username, ip, "SUCCESS", "Brasil")

    # Cenário 2: usuário que esqueceu a senha (3 erros e depois acerta)
    moment = start + timedelta(hours=2)
    for i in range(3):
        add_event(events, moment + timedelta(seconds=30 * i),
                  "carla", "10.0.0.15", "FAILED", "Brasil")
    add_event(events, moment + timedelta(seconds=120),
              "carla", "10.0.0.15", "SUCCESS", "Brasil")

    # Cenário 3: força bruta forte (18 falhas em ~4 min, sem sucesso)
    moment = start + timedelta(hours=3)
    guesses = ["admin", "root", "test", "user"]
    for i in range(18):
        add_event(events, moment + timedelta(seconds=13 * i),
                  random.choice(guesses), "203.0.113.45", "FAILED", "Desconhecido")

    # Cenário 4: 7 falhas seguidas de SUCESSO (credencial possivelmente descoberta)
    moment = start + timedelta(hours=5)
    for i in range(7):
        add_event(events, moment + timedelta(seconds=50 * i),
                  "admin", "198.51.100.23", "FAILED", "Desconhecido")
    add_event(events, moment + timedelta(seconds=370),
              "admin", "198.51.100.23", "SUCCESS", "Desconhecido")

    # Cenário 5: 5 falhas rápidas, sem sucesso (risco médio)
    moment = start + timedelta(hours=6)
    for i in range(5):
        add_event(events, moment + timedelta(seconds=25 * i),
                  "guest", "198.51.100.99", "FAILED", "Desconhecido")

    # Cenário 6: ataque LENTO (1 falha a cada 30 min) - o detector não pega
    moment = start + timedelta(hours=1)
    for i in range(6):
        add_event(events, moment + timedelta(minutes=30 * i),
                  "admin", "192.0.2.77", "FAILED", "Desconhecido")

    # Ordena por horário (o formato ano-mês-dia ordena certo como texto)
    events = sorted(events, key=lambda event: event["timestamp"])

    file_path.parent.mkdir(parents=True, exist_ok=True)  # cria a pasta data
    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["timestamp", "username", "ip", "status", "country"])
        writer.writeheader()      # escreve a linha de títulos
        writer.writerows(events)  # escreve todos os eventos
    return len(events)


if __name__ == "__main__":
    total = generate_logs()
    print(f"{total} eventos fictícios gerados em {LOG_FILE}")
