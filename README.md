# Anime Pipeline

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

Pipeline de engenharia de dados em Python que coleta o ranking de animes da Tenrai API, valida os dados, carrega no PostgreSQL e guarda um histórico diário das métricas.

## Arquitetura

```mermaid
flowchart LR
    API[Tenrai API] -->|extração| RAW[("Bronze<br/>JSON bruto por data")]
    RAW -->|transformação| VAL{Validação}
    VAL -->|inválido| STOP[Pipeline interrompido]
    VAL -->|válido| PROC[("JSON processado")]
    PROC -->|carga| DB[("Silver<br/>PostgreSQL")]
    DB -.-> GOLD["Gold<br/>análises em SQL (planejada)"]
```

## O que o pipeline faz

- Extrai até 40 páginas do ranking (cerca de 1000 animes), com retry em erros temporários
- Preserva o JSON bruto por data de coleta
- Remove animes repetidos entre páginas
- Interrompe a execução se a coleta estiver incompleta, tiver menos de 900 animes ou contiver dados inválidos
- Atualiza os registros existentes (upsert) e substitui os vínculos de cada anime
- Guarda um snapshot diário de nota, votos, posição, popularidade, membros e favoritos

## Como executar

Requisitos: Python 3.12+, Docker e Git.

```bash
git clone https://github.com/yxsavior/anime-pipeline.git
cd anime-pipeline
python -m venv .venv
source .venv/bin/activate       # Windows (PowerShell): .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
cp .env.example .env
docker compose up -d
python -m src.main
```

Para rodar o pipeline dentro do Docker, em vez de `python -m src.main`:

```bash
docker compose run --rm --build pipeline
```

O serviço usa o banco da rede do Compose e grava os arquivos em `data/` por meio de um volume.

Para reprocessar uma coleta já salva, sem chamar a API:

```bash
python -m src.main --date AAAA-MM-DD --skip-extract
```

Reprocessar uma data antiga grava os snapshots daquele dia sem sobrescrever os animes e vínculos que já têm dados mais recentes no banco.

A coleta diária do GitHub Actions guarda o JSON bruto por 90 dias, como artifact da execução. Para reprocessar um desses dias, baixe o artifact e extraia o conteúdo em `data/raw/`.

Se o volume do banco for anterior a uma mudança no schema, aplique-o novamente (cria apenas as tabelas que faltam):

```bash
docker compose exec postgres psql -U anime -d anime_db -f /docker-entrypoint-initdb.d/schema.sql
```

## Testes e qualidade

```bash
python -m pytest                          # todos (exige o banco ligado)
python -m pytest -m "not integration"     # sem os testes de banco
python -m ruff check .
python -m ruff format --check .
```

## Estrutura

```text
anime-pipeline/
├── sql/schema.sql        # tabelas
├── Dockerfile            # imagem do pipeline
├── src/
│   ├── main.py           # orquestra as etapas
│   ├── config.py         # configuração e variáveis de ambiente
│   ├── ingestion/        # API e extração
│   ├── transformation/   # transformação e validação
│   ├── loading/          # carga no PostgreSQL
│   └── utils/            # leitura e escrita de arquivos
├── tests/
├── docs/                 # em revisão
└── notebooks/            # exploração inicial da API
```

## Próximas etapas

- Camada Gold com análises em SQL
- Logs e métricas
- CI com GitHub Actions
- Aplicação em Docker e orquestração com Airflow
- Atualização de `docs/` e do notebook, que ainda citam a Jikan API (fonte usada no início do projeto)