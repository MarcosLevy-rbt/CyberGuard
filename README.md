# CyberGuard — Security Log Analyzer

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![Blue Team](https://img.shields.io/badge/Security-Blue%20Team-2563EB)
![Testes](https://img.shields.io/badge/testes-unittest-green)

Analisador de logs de autenticação voltado para **segurança defensiva (Blue Team)**.
Simula parte do trabalho de um analista de SOC N1: ler logs de login, detectar
padrões de **possível força bruta**, classificar o risco e gerar relatórios.

> Todos os dados são **fictícios**. Nenhum sistema real é acessado ou atacado.

## Por que este projeto é importante

Ataques de **força bruta** (*brute force*) tentam adivinhar senhas com muitas
tentativas seguidas. Eles deixam rastros nos logs: várias falhas de login do mesmo
IP em pouco tempo. Em um SOC, ninguém lê milhares de linhas à mão. Ferramentas
automatizam a triagem e mostram o que precisa de atenção primeiro. O CyberGuard
mostra essa lógica de ponta a ponta, em Python simples.

## O que ele faz

1. Gera logs fictícios com vários cenários (tráfego normal, erro de digitação,
   ataque forte, ataque seguido de sucesso, ataque lento).
2. Lê o CSV e agrupa os eventos por IP.
3. Conta falhas dentro de uma **janela de tempo** (padrão: 10 minutos).
4. Classifica o risco de cada IP e explica o motivo.
5. Exporta relatórios em CSV e JSON.

## Regras de detecção (configuráveis em `analyzer.py`)

| Condição (na janela de 10 min) | Risco |
|---|---|
| 3 a 4 falhas | BAIXO |
| 5 a 9 falhas | MÉDIO |
| 10 ou mais falhas | ALTO |
| 5 ou mais falhas **e** login com sucesso após a primeira falha do IP | ALTO |

## Como executar

Requisito: Python 3.10 ou superior (sem bibliotecas externas).

```bash
git clone https://github.com/MarcosLevy-rbt/CyberGuard.git
cd CyberGuard
```

```bash
py main.py                 # Windows
python3 main.py            # Linux/macOS
py -m unittest -v          # testes no Windows
python3 -m unittest -v     # testes no Linux/macOS
```

O repositório inclui um CSV de demonstração. Se ele não existir, será criado automaticamente. Para recriar os logs fictícios, execute `python generate_logs.py`.
Os relatórios aparecem em `reports/`.

## Estrutura

```
CyberGuard/
├── main.py             # orquestra o fluxo e mostra os resultados
├── generate_logs.py    # cria os logs fictícios
├── analyzer.py         # leitura, agrupamento, regras e classificação
├── report.py           # exportação CSV/JSON
├── test_analyzer.py    # testes das regras
├── data/               # logs de entrada
└── reports/            # relatórios gerados
```

## Exemplo de saída

```
RISCO   IP               FALHAS/JANELA  FALHAS  USUÁRIOS  SUCESSO APÓS
ALTO    203.0.113.45     18             18      4         não
ALTO    198.51.100.23    7              7       1         SIM
MÉDIO   198.51.100.99    5              5       1         não
BAIXO   10.0.0.15        3              3       1         SIM
```

Resultado da execução com os dados de exemplo: **73 eventos**, 9 IPs distintos, 39 falhas, 34 sucessos e 4 alertas (2 altos, 1 médio e 1 baixo).

## Competências demonstradas

- Python: funções, listas, dicionários, conjuntos e tratamento de datas.
- Segurança defensiva: análise de logs, triagem de alertas e classificação por risco.
- Algoritmos: janela deslizante para contagem de eventos em um intervalo de tempo.
- Manipulação de arquivos CSV e JSON, modularização e testes unitários com `unittest`.

Os quatro testes incluídos verificam a contagem de falhas rápidas, a limitação de ataques lentos, os níveis de risco e a elevação de risco após um login bem-sucedido.

## Limitações e falsos positivos

- **Alerta não é ataque confirmado.** É uma atividade suspeita que precisa de
  análise humana.
- **Falso positivo:** um usuário que erra a senha 3 vezes gera alerta BAIXO.
- **Falso negativo:** ataques *lentos* (1 tentativa a cada 30 min) escapam da janela
  de 10 minutos. Há um teste que documenta isso.
- O sucesso após falhas é verificado por IP, sem exigir o mesmo usuário ou que o sucesso ocorra dentro da janela de 10 minutos.
- Não considera geolocalização, lista de IPs conhecidos ou horário incomum.
- Atacantes com muitos IPs diferentes dividem as tentativas e podem passar
  despercebidos.

## Próximos passos

- Dashboard interativo com Streamlit (indicadores, gráficos, filtros).
- Detecção de um mesmo usuário atacado por vários IPs.
- Lista de IPs confiáveis para reduzir falsos positivos.

## Autor

Marcos Levy — estudante de Ciência da Computação, com foco em desenvolvimento Python e aprendizado de cibersegurança.

## Aviso

Projeto educacional. Use apenas com dados simulados ou ambientes próprios e autorizados.
